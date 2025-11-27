"""
Shift Management Module endpoints and logic
Handles personnel, teams, and attendance management
"""

from flask import Blueprint, request, jsonify
from datetime import datetime
import os
from modules.csv_parser import CSVParser

shift_bp = Blueprint('shift', __name__)

# Store personnel and teams data in memory (in production, use database)
PERSONNEL_DATA = []
TEAMS_DATA = []

# Get the directory where this module is located (backend/modules/)
MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
# Go up one level to backend/, then into uploads/
DATA_FOLDER = os.path.join(os.path.dirname(MODULE_DIR), 'uploads')

def auto_load_personnel_data():
    """Automatically load and parse personnel data from uploads folder"""
    global PERSONNEL_DATA, TEAMS_DATA
    
    try:
        # Look for CSV files in uploads folder
        if not os.path.exists(DATA_FOLDER):
            os.makedirs(DATA_FOLDER, exist_ok=True)
            return None
        
        # Find shift/personnel CSV files
        csv_files = [f for f in os.listdir(DATA_FOLDER) 
                    if ('shift' in f.lower() or 'personnel' in f.lower()) 
                    and f.endswith('.csv')]
        
        if not csv_files:
            return None
        
        # Use the most recent CSV file
        csv_files.sort(key=lambda x: os.path.getmtime(os.path.join(DATA_FOLDER, x)), reverse=True)
        csv_file = os.path.join(DATA_FOLDER, csv_files[0])
        
        # Parse CSV
        parser = CSVParser(csv_file)
        result = parser.parse()
        
        # Update global data
        PERSONNEL_DATA = result['personnel']
        TEAMS_DATA = result['teams']
        
        print(f"✅ Auto-loaded {len(PERSONNEL_DATA)} personnel from {csv_files[0]}")
        
        return result
    except Exception as e:
        print(f"Auto-load personnel failed: {str(e)}")
        return None

@shift_bp.route('/upload', methods=['POST'])
def upload_shift_data():
    """Upload CSV file for shift management data"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        # Save temp file
        from werkzeug.utils import secure_filename
        temp_path = os.path.join('uploads', secure_filename(file.filename))
        os.makedirs('uploads', exist_ok=True)
        file.save(temp_path)

        try:
            # Parse CSV
            parser = CSVParser(temp_path)
            result = parser.parse()

            # Update global data
            global PERSONNEL_DATA, TEAMS_DATA
            PERSONNEL_DATA = result['personnel']
            TEAMS_DATA = result['teams']
        finally:
            # Clean up temp file (ensure it's always removed)
            if os.path.exists(temp_path):
                os.remove(temp_path)

        return jsonify({
            'status': 'success',
            'message': f"Uploaded {result['totalPersonnel']} personnel and created {result['totalTeams']} teams",
            'personnel': PERSONNEL_DATA,
            'teams': TEAMS_DATA,
            'summary': result['summary'],
            'totalPersonnel': result['totalPersonnel'],
            'totalTeams': result['totalTeams']
        }), 200

    except Exception as e:
        return jsonify({'error': 'Upload failed', 'message': str(e)}), 500

@shift_bp.route('/personnel', methods=['GET'])
def get_personnel():
    """Get all personnel - auto-loads data if not already loaded"""
    if not PERSONNEL_DATA:
        # Try to auto-load data
        auto_load_personnel_data()
    
    # Check if 'all' parameter is set to include absent personnel
    include_all = request.args.get('all', 'false').lower() == 'true'
    
    if include_all:
        # Return all personnel for attendance tracking
        return jsonify({
            'personnel': PERSONNEL_DATA,
            'total': len(PERSONNEL_DATA)
        }), 200
    
    # Filter only present personnel for team assignments
    present_personnel = [p for p in PERSONNEL_DATA if p.get('status') == 'Present']
    
    return jsonify({
        'personnel': present_personnel,
        'total': len(present_personnel),
        'totalAll': len(PERSONNEL_DATA),
        'absent': len(PERSONNEL_DATA) - len(present_personnel)
    }), 200

@shift_bp.route('/personnel', methods=['POST'])
def add_personnel():
    """Add new personnel"""
    try:
        payload = request.get_json()

        # Validate required fields
        if not payload.get('staffId') or not payload.get('name'):
            return jsonify({'error': 'Staff ID and Name are required'}), 400

        # Create personnel object
        personnel = {
            'id': len(PERSONNEL_DATA) + 1,
            'staffId': payload.get('staffId'),
            'name': payload.get('name'),
            'role': payload.get('role', 'Technician'),
            'shift': payload.get('shift', 'A'),
            'subShift': payload.get('subShift', 'A1'),
            'typeRatings': payload.get('typeRatings', []),
            'authorizations': payload.get('authorizations', []),
            'status': payload.get('status', 'Present'),
            'workload': 0,
            'activeJobCount': 0,
            'expectedFinishTime': None,
            'slotRiskFlag': False,
            'eligibility': {
                'operation': True,
                'maintenance': True,
                'noGoEligible': 'CS' in payload.get('authorizations', [])
            },
            'notes': payload.get('notes', ''),
            'lastTasks': [],
            'createdAt': datetime.now().isoformat()
        }

        PERSONNEL_DATA.append(personnel)

        return jsonify({
            'status': 'success',
            'message': f"Personnel {payload.get('name')} added successfully",
            'personnel': PERSONNEL_DATA
        }), 201

    except Exception as e:
        return jsonify({'error': 'Failed to add personnel', 'message': str(e)}), 500

@shift_bp.route('/personnel/<int:personnel_id>', methods=['PUT'])
def update_personnel(personnel_id):
    """Update personnel information"""
    try:
        payload = request.get_json()

        # Find personnel
        personnel = next((p for p in PERSONNEL_DATA if p['id'] == personnel_id), None)
        if not personnel:
            return jsonify({'error': 'Personnel not found'}), 404

        # Update fields
        for key in ['name', 'role', 'shift', 'subShift', 'status', 'notes']:
            if key in payload:
                personnel[key] = payload[key]

        if 'typeRatings' in payload:
            personnel['typeRatings'] = payload['typeRatings']

        if 'authorizations' in payload:
            personnel['authorizations'] = payload['authorizations']
            personnel['eligibility']['noGoEligible'] = 'CS' in payload['authorizations']

        return jsonify({
            'status': 'success',
            'message': 'Personnel updated successfully',
            'personnel': PERSONNEL_DATA
        }), 200

    except Exception as e:
        return jsonify({'error': 'Failed to update personnel', 'message': str(e)}), 500

@shift_bp.route('/teams', methods=['GET'])
def get_teams():
    """Get all teams - auto-loads data if not already loaded"""
    if not PERSONNEL_DATA:
        # Try to auto-load data
        auto_load_personnel_data()
    
    # Filter teams to only include present members
    filtered_teams = []
    for team in TEAMS_DATA:
        # Get present members only
        present_members = [
            m for m in team.get('members', [])
            if any(p.get('id') == m and p.get('status') == 'Present' for p in PERSONNEL_DATA)
        ]
        
        # Skip team if no present members
        if not present_members:
            continue
        
        # Create filtered team
        filtered_team = team.copy()
        filtered_team['members'] = present_members
        filtered_team['totalMembers'] = len(present_members)
        
        filtered_teams.append(filtered_team)
    
    return jsonify({
        'teams': filtered_teams,
        'total': len(filtered_teams),
        'totalAll': len(TEAMS_DATA)
    }), 200

@shift_bp.route('/teams', methods=['POST'])
def create_team():
    """Create new team"""
    try:
        payload = request.get_json()

        # Validate required fields
        if not payload.get('leader') or not payload.get('members'):
            return jsonify({'error': 'Leader and members are required'}), 400

        if len(payload['members']) == 0:
            return jsonify({'error': 'Team must have at least one member'}), 400

        # Get leader info
        leader_id = payload.get('leader')
        leader = next((p for p in PERSONNEL_DATA if p['id'] == leader_id), None)

        if not leader:
            return jsonify({'error': 'Leader not found'}), 404

        # Create team
        team = {
            'id': len(TEAMS_DATA) + 1,
            'teamName': payload.get('teamName', f"Team {datetime.now().strftime('%Y%m%d_%H%M%S')}"),
            'leader': leader['name'],
            'leaderId': leader_id,
            'members': payload.get('members', []),
            'type': payload.get('type', 'mixed'),  # operation, maintenance, mixed
            'shift': payload.get('shift', 'A1'),
            'workload': 0,
            'activeJobs': 0,
            'typeRatings': leader.get('typeRatings', []),
            'authorizations': leader.get('authorizations', []),
            'createdAt': datetime.now().isoformat()
        }

        TEAMS_DATA.append(team)

        return jsonify({
            'status': 'success',
            'message': f"Team created successfully",
            'teams': TEAMS_DATA
        }), 201

    except Exception as e:
        return jsonify({'error': 'Failed to create team', 'message': str(e)}), 500

@shift_bp.route('/teams/<int:team_id>', methods=['PUT'])
def update_team(team_id):
    """Update team information"""
    try:
        payload = request.get_json()

        # Find team
        team = next((t for t in TEAMS_DATA if t['id'] == team_id), None)
        if not team:
            return jsonify({'error': 'Team not found'}), 404

        # Update fields
        for key in ['teamName', 'type', 'shift', 'members']:
            if key in payload:
                team[key] = payload[key]

        return jsonify({
            'status': 'success',
            'message': 'Team updated successfully',
            'teams': TEAMS_DATA
        }), 200

    except Exception as e:
        return jsonify({'error': 'Failed to update team', 'message': str(e)}), 500

@shift_bp.route('/teams/<int:team_id>', methods=['DELETE'])
def delete_team(team_id):
    """Delete a team"""
    global TEAMS_DATA
    try:
        # Find team
        team = next((t for t in TEAMS_DATA if t['id'] == team_id), None)
        if not team:
            return jsonify({'error': 'Team not found'}), 404

        # Remove team from list
        TEAMS_DATA = [t for t in TEAMS_DATA if t['id'] != team_id]

        return jsonify({
            'status': 'success',
            'message': f"Team '{team.get('teamName', 'Unknown')}' deleted successfully",
            'teams': TEAMS_DATA
        }), 200

    except Exception as e:
        return jsonify({'error': 'Failed to delete team', 'message': str(e)}), 500

@shift_bp.route('/attendance', methods=['PUT'])
def update_attendance():
    """Update personnel attendance"""
    try:
        payload = request.get_json()

        personnel_id = payload.get('personnelId')
        status = payload.get('status')
        date = payload.get('date')

        # Find personnel
        personnel = next((p for p in PERSONNEL_DATA if p['id'] == personnel_id), None)
        if not personnel:
            return jsonify({'error': 'Personnel not found'}), 404

        # Update status
        personnel['status'] = status
        personnel['lastStatusUpdate'] = datetime.now().isoformat()
        personnel['lastStatusDate'] = date

        # If absent, store reason
        if status == 'Absent':
            personnel['absentReason'] = payload.get('absentReason', 'Unknown')

        return jsonify({
            'status': 'success',
            'message': 'Attendance updated successfully',
            'personnel': PERSONNEL_DATA
        }), 200

    except Exception as e:
        return jsonify({'error': 'Failed to update attendance', 'message': str(e)}), 500

@shift_bp.route('/workload/<int:personnel_id>', methods=['GET'])
def get_workload(personnel_id):
    """Get personnel workload information"""
    try:
        personnel = next((p for p in PERSONNEL_DATA if p['id'] == personnel_id), None)
        if not personnel:
            return jsonify({'error': 'Personnel not found'}), 404

        return jsonify({
            'personnelId': personnel_id,
            'name': personnel['name'],
            'workload': personnel['workload'],
            'activeJobCount': personnel['activeJobCount'],
            'expectedFinishTime': personnel['expectedFinishTime'],
            'slotRiskFlag': personnel['slotRiskFlag']
        }), 200

    except Exception as e:
        return jsonify({'error': 'Failed to get workload', 'message': str(e)}), 500

@shift_bp.route('/teams/<int:team_id>/workload', methods=['GET'])
def get_team_workload(team_id):
    """Get team workload information"""
    try:
        team = next((t for t in TEAMS_DATA if t['id'] == team_id), None)
        if not team:
            return jsonify({'error': 'Team not found'}), 404

        # Calculate team workload from members
        members_workload = []
        for member_id in team['members']:
            member = next((p for p in PERSONNEL_DATA if p['id'] == member_id), None)
            if member:
                members_workload.append({
                    'memberId': member_id,
                    'name': member['name'],
                    'workload': member['workload']
                })

        avg_workload = sum(m['workload'] for m in members_workload) / len(members_workload) if members_workload else 0

        return jsonify({
            'teamId': team_id,
            'teamName': team['teamName'],
            'totalWorkload': team['workload'],
            'averageMemberWorkload': avg_workload,
            'membersWorkload': members_workload,
            'activeJobs': team['activeJobs']
        }), 200

    except Exception as e:
        return jsonify({'error': 'Failed to get team workload', 'message': str(e)}), 500
