"""
Operation Module endpoints and logic
Handles task management, assignment, and on-call operations
"""

from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import os
from .excel_parser import ExcelParser
from .flight_parser import FlightParser
from datetime import datetime
from dateutil import parser as date_parser
from . import shift

operation_bp = Blueprint('operation', __name__)

# Store parsed data in memory (in production, use database)
PARSED_DATA = {}
TEAM_ASSIGNMENTS = {}  # Track team assignments and detect conflicts

ALLOWED_EXTENSIONS = {'xlsx', 'xls'}
# Get the directory where this module is located (backend/modules/)
MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
# Go up one level to backend/, then into uploads/
DATA_FOLDER = os.path.join(os.path.dirname(MODULE_DIR), 'uploads')

def auto_load_data():
    """Automatically load and parse data from uploads folder"""
    try:
        # Look for Excel files in uploads folder
        if not os.path.exists(DATA_FOLDER):
            os.makedirs(DATA_FOLDER, exist_ok=True)
            return None
        
        # Find operation data file (Lmp-Operation-Export)
        operation_files = [f for f in os.listdir(DATA_FOLDER) 
                          if 'operation' in f.lower() and f.endswith(('.xlsx', '.xls'))]
        
        # Find flight data file (FlightsList)
        flight_files = [f for f in os.listdir(DATA_FOLDER) 
                       if 'flight' in f.lower() and f.endswith(('.xlsx', '.xls'))]
        
        if not operation_files:
            return None
        
        # Use the most recent operation file
        operation_files.sort(key=lambda x: os.path.getmtime(os.path.join(DATA_FOLDER, x)), reverse=True)
        operation_file = os.path.join(DATA_FOLDER, operation_files[0])
        
        # Parse operation data
        parser = ExcelParser(operation_file)
        result = parser.parse()
        
        # Parse flight data if available
        flight_data = None
        if flight_files:
            flight_files.sort(key=lambda x: os.path.getmtime(os.path.join(DATA_FOLDER, x)), reverse=True)
            flight_file = os.path.join(DATA_FOLDER, flight_files[0])
            
            flight_parser = FlightParser(flight_file)
            flight_data = flight_parser.parse()
            
            # Integrate flight data with aircraft data
            result = _integrate_flight_data(result, flight_data)
            
            PARSED_DATA['flights'] = flight_data
            PARSED_DATA['flight_source'] = flight_files[0]
        
        PARSED_DATA['current'] = result
        PARSED_DATA['parser'] = parser
        PARSED_DATA['source_file'] = operation_files[0]
        
        return result
    except Exception as e:
        print(f"Auto-load failed: {str(e)}")
        return None


def _integrate_flight_data(operation_data, flight_data):
    """Integrate flight schedule data with operation data"""
    try:
        aircraft_flights = flight_data.get('aircraftFlights', {})
        
        for aircraft in operation_data['aircrafts']:
            ac_tail = aircraft['tail']
            
            # Get flights for this aircraft
            flights = aircraft_flights.get(ac_tail, [])
            
            if flights:
                # Find schedule start and end times from jobs
                schedule_times = []
                for job in aircraft.get('jobs', []):
                    if job.get('scheduleStart'):
                        schedule_times.append(job['scheduleStart'])
                    if job.get('scheduleEnd'):
                        schedule_times.append(job['scheduleEnd'])
                
                # Find the closest flight based on schedule times
                current_flight = None
                if schedule_times and flights:
                    # Parse schedule times
                    parsed_schedule_times = []
                    for time_str in schedule_times:
                        try:
                            if isinstance(time_str, str):
                                # Try Turkish format
                                try:
                                    t = datetime.strptime(time_str, '%d.%m.%Y %H:%M')
                                    parsed_schedule_times.append(t)
                                except:
                                    # Try ISO format
                                    try:
                                        t = datetime.fromisoformat(time_str.replace('Z', '+00:00'))
                                        parsed_schedule_times.append(t)
                                    except:
                                        pass
                        except:
                            pass
                    
                    if parsed_schedule_times:
                        # Get earliest and latest schedule times
                        earliest_schedule = min(parsed_schedule_times)
                        latest_schedule = max(parsed_schedule_times)
                        
                        # Find flight that overlaps with schedule window
                        best_flight = None
                        min_distance = float('inf')
                        
                        for flight in flights:
                            # Parse flight times
                            flight_arr = None
                            flight_dep = None
                            
                            if flight.get('arrivalTime'):
                                try:
                                    flight_arr = datetime.strptime(flight['arrivalTime'], '%d.%m.%Y %H:%M')
                                except:
                                    pass
                            
                            if flight.get('departureTime'):
                                try:
                                    flight_dep = datetime.strptime(flight['departureTime'], '%d.%m.%Y %H:%M')
                                except:
                                    pass
                            
                            # Calculate distance from schedule window
                            if flight_arr and flight_dep:
                                # Check if flight overlaps with schedule
                                flight_start = flight_arr
                                flight_end = flight_dep
                                
                                # Calculate distance (0 if overlapping, otherwise minimum gap)
                                if flight_end >= earliest_schedule and flight_start <= latest_schedule:
                                    # Overlapping - perfect match
                                    distance = 0
                                elif flight_end < earliest_schedule:
                                    # Flight ends before schedule starts
                                    distance = (earliest_schedule - flight_end).total_seconds()
                                else:
                                    # Flight starts after schedule ends
                                    distance = (flight_start - latest_schedule).total_seconds()
                                
                                if distance < min_distance:
                                    min_distance = distance
                                    best_flight = flight
                        
                        current_flight = best_flight
                    else:
                        # No valid schedule times, use first flight
                        current_flight = sorted(flights, key=lambda f: f.get('arrivalTime', '') or '')[0]
                else:
                    # No schedule times, use first flight
                    current_flight = sorted(flights, key=lambda f: f.get('arrivalTime', '') or '')[0]
                
                if current_flight:
                    # Update aircraft with flight data
                    aircraft['flightInfo'] = {
                        'flightNumber': current_flight.get('flightNumber', ''),
                        'previousFlight': current_flight.get('previousFlight', ''),
                        'from': current_flight.get('from', ''),
                        'to': current_flight.get('to', ''),
                        'eta': current_flight.get('eta', ''),
                        'etd': current_flight.get('etd', ''),
                        'stand': current_flight.get('stand', ''),
                        'state': current_flight.get('state', ''),
                        'arrivalTime': current_flight.get('arrivalTime', ''),
                        'departureTime': current_flight.get('departureTime', '')
                    }
                    
                    # Update LETA and LETD with flight times
                    if current_flight.get('arrivalTime'):
                        aircraft['leta'] = current_flight['arrivalTime']
                    
                    if current_flight.get('departureTime'):
                        aircraft['letd'] = current_flight['departureTime']
                    
                    # Update park position if available
                    if current_flight.get('stand'):
                        aircraft['parkPosition'] = current_flight['stand']
                    
                    # Recalculate ground time based on flight times
                    if current_flight.get('arrivalTime') and current_flight.get('departureTime'):
                        from datetime import datetime
                        try:
                            arr = datetime.strptime(current_flight['arrivalTime'], '%d.%m.%Y %H:%M')
                            dep = datetime.strptime(current_flight['departureTime'], '%d.%m.%Y %H:%M')
                            delta = dep - arr
                            hours = int(delta.total_seconds() / 3600)
                            minutes = int((delta.total_seconds() % 3600) / 60)
                            aircraft['groundTime'] = f"{hours}h {minutes}m"
                        except:
                            pass
        
        return operation_data
        
    except Exception as e:
        print(f"Error integrating flight data: {e}")
        return operation_data


def check_schedule_conflict(job1, job2):
    """Check if two jobs have overlapping schedules"""
    try:
        def parse_time(time_str):
            if not time_str:
                return None
            # Try Turkish format first (DD.MM.YYYY HH:MM)
            try:
                return datetime.strptime(str(time_str), '%d.%m.%Y %H:%M')
            except:
                # Try ISO format
                try:
                    return datetime.fromisoformat(str(time_str))
                except:
                    return None

        start1 = parse_time(job1.get('scheduleStart'))
        end1 = parse_time(job1.get('scheduleEnd'))
        start2 = parse_time(job2.get('scheduleStart'))
        end2 = parse_time(job2.get('scheduleEnd'))

        if not all([start1, end1, start2, end2]):
            return False

        # Check if ranges overlap
        return not (end1 <= start2 or end2 <= start1)
    except:
        return False

@operation_bp.route('/aircrafts', methods=['GET'])
def get_aircrafts():
    """Get all parsed aircrafts - auto-loads data if not already loaded"""
    if 'current' not in PARSED_DATA:
        # Try to auto-load data
        result = auto_load_data()
        if not result:
            return jsonify({'aircrafts': [], 'message': 'No data files found in uploads folder'}), 200

    data = PARSED_DATA['current']
    
    response = {
        'aircrafts': data['aircrafts'],
        'totalAircrafts': data['totalAircrafts'],
        'totalJobs': data['totalJobs'],
        'jobsByType': data['jobsByType'],
        'sourceFile': PARSED_DATA.get('source_file', 'unknown')
    }
    
    # Add flight data if available
    if 'flights' in PARSED_DATA:
        response['flightData'] = {
            'totalFlights': PARSED_DATA['flights'].get('totalFlights', 0),
            'sourceFile': PARSED_DATA.get('flight_source', 'unknown')
        }
    
    return jsonify(response), 200

@operation_bp.route('/assign', methods=['POST'])
def assign_task():
    """Assign task to team"""
    try:
        payload = request.get_json()
        aircraft_id = payload.get('aircraftId')
        task_id = payload.get('taskId')
        team_id = payload.get('teamId')

        if not all([aircraft_id, task_id]):
            return jsonify({'error': 'Missing required fields'}), 400

        if 'current' not in PARSED_DATA:
            return jsonify({'error': 'No data loaded'}), 400

        # Get aircraft and job
        aircrafts = PARSED_DATA['current']['aircrafts']
        aircraft = next((ac for ac in aircrafts if ac['id'] == aircraft_id), None)

        if not aircraft:
            return jsonify({'error': 'Aircraft not found'}), 404

        # Find and update job
        job = next((j for j in aircraft['jobs'] if j['id'] == task_id), None)
        if not job:
            return jsonify({'error': 'Job not found'}), 404

        # If team_id is None, unassign the job
        if team_id is None:
            job['assignedTeam'] = None
            job.pop('assignedAt', None)
            aircraft['slotConflict'] = False
            
            return jsonify({
                'status': 'success',
                'message': 'Task unassigned successfully',
                'aircrafts': aircrafts
            }), 200

        # Get team information from shift module
        team_name = f'Team {team_id}'
        team_leader = f'Team Lead {team_id}'

        # Try to get team data from shift module if available
        try:
            team_data = next((t for t in shift.TEAMS_DATA if str(t.get('id')) == str(team_id)), None)
            if team_data:
                team_name = team_data.get('teamName', team_name)
                team_leader = team_data.get('leader', team_leader)
        except:
            pass

        # Update job with assignment
        job['assignedTeam'] = {
            'id': team_id,
            'name': team_name,
            'leader': team_leader
        }
        job['assignedAt'] = datetime.now().isoformat()

        # Detect schedule conflicts
        conflicting_jobs = []
        aircraft['slotConflict'] = False

        for other_job in aircraft['jobs']:
            if other_job['id'] != task_id and check_schedule_conflict(job, other_job):
                conflicting_jobs.append({
                    'jobId': other_job['id'],
                    'description': other_job.get('description', ''),
                    'scheduleStart': other_job.get('scheduleStart', ''),
                    'scheduleEnd': other_job.get('scheduleEnd', '')
                })
                aircraft['slotConflict'] = True

        return jsonify({
            'status': 'success',
            'message': f"Task assigned successfully",
            'conflicts': conflicting_jobs if conflicting_jobs else None,
            'slotConflict': aircraft['slotConflict'],
            'aircrafts': aircrafts
        }), 200

    except Exception as e:
        return jsonify({'error': 'Assignment failed', 'message': str(e)}), 500

@operation_bp.route('/oncall', methods=['POST'])
def create_oncall_task():
    """Create new on-call task"""
    try:
        payload = request.get_json()
        aircraft_id = payload.get('aircraftId')

        if not aircraft_id:
            return jsonify({'error': 'Aircraft ID required'}), 400

        if 'current' not in PARSED_DATA:
            return jsonify({'error': 'No data loaded'}), 400

        # Get aircraft
        aircrafts = PARSED_DATA['current']['aircrafts']
        aircraft = next((ac for ac in aircrafts if ac['id'] == aircraft_id), None)

        if not aircraft:
            return jsonify({'error': 'Aircraft not found'}), 404

        # Create new on-call job
        new_job = {
            'id': f"{aircraft_id}_oncall_{len(aircraft['onCallJobs'])}",
            'itemType': 'On-Call',
            'aircraftId': aircraft_id,
            'description': payload.get('faultTitle', ''),
            'ata': payload.get('ata', ''),
            'priority': {'routine': 2, 'critical': 1, 'nogo': 0}.get(payload.get('severity', 'routine'), 2),
            'restriction': {'nogo': 'NO_GO', 'critical': 'CRITICAL_LIMITS', 'routine': None}.get(payload.get('severity', 'routine')),
            'scheduleStart': datetime.now().isoformat(),
            'scheduleEnd': None,
            'estimatedDuration': payload.get('estimatedDuration', 30),
            'assignedTeam': None,
            'reference': payload.get('reference', ''),
            'notes': payload.get('notes', '')
        }

        # Add to aircraft
        aircraft['onCallJobs'].append(new_job)
        aircraft['jobs'].append(new_job)

        return jsonify({
            'status': 'success',
            'message': 'On-call task created successfully',
            'aircrafts': aircrafts
        }), 201

    except Exception as e:
        return jsonify({'error': 'On-call creation failed', 'message': str(e)}), 500

@operation_bp.route('/reports/aircraft-pack/<aircraft_id>', methods=['GET'])
def get_aircraft_pack_report(aircraft_id):
    """Generate aircraft job pack report"""
    try:
        if 'current' not in PARSED_DATA:
            return jsonify({'error': 'No data loaded'}), 400

        aircrafts = PARSED_DATA['current']['aircrafts']
        aircraft = next((ac for ac in aircrafts if ac['id'] == aircraft_id), None)

        if not aircraft:
            return jsonify({'error': 'Aircraft not found'}), 404

        report = {
            'aircraftId': aircraft['id'],
            'tail': aircraft['tail'],
            'acType': aircraft['acType'],
            'leta': aircraft['leta'],
            'letd': aircraft['letd'],
            'remainingToDaily': aircraft['remainingToDaily'],
            'assignedTeam': aircraft['jobs'][0].get('assignedTeam') if aircraft['jobs'] else None,
            'jobs': {
                'daily': aircraft['dailyJobs'],
                'oncall': aircraft['onCallJobs'],
                'scheduled': aircraft['scheduledJobs']
            },
            'generatedAt': datetime.now().isoformat()
        }

        return jsonify(report), 200

    except Exception as e:
        return jsonify({'error': 'Report generation failed', 'message': str(e)}), 500
