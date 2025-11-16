"""
Data Processing Module - Python utilities for data transformation and CSS styling
Handles data normalization, styling calculations, and report generation
"""

from datetime import datetime, timedelta
import json
from typing import Dict, List, Tuple
import re
import csv
from io import StringIO

class DataProcessor:
    """Main data processor for LMP data transformations"""

    def __init__(self):
        self.style_mappings = {
            'critical': {'bg': '#fee2e2', 'border': '#dc2626', 'text': '#7f1d1d'},
            'warning': {'bg': '#fef3c7', 'border': '#f59e0b', 'text': '#92400e'},
            'success': {'bg': '#d1fae5', 'border': '#10b981', 'text': '#065f46'},
            'info': {'bg': '#dbeafe', 'border': '#3b82f6', 'text': '#1e3a8a'},
            'neutral': {'bg': '#f3f4f6', 'border': '#9ca3af', 'text': '#374151'}
        }

    def process_aircraft_data(self, aircraft_list: List[Dict]) -> List[Dict]:
        """
        Process and enhance aircraft data with styling and calculations
        """
        processed = []

        for aircraft in aircraft_list:
            processed_ac = self._calculate_aircraft_styles(aircraft)
            processed_ac = self._calculate_slot_metrics(processed_ac)
            processed_ac = self._calculate_workload_distribution(processed_ac)
            processed.append(processed_ac)

        return processed

    def _calculate_aircraft_styles(self, aircraft: Dict) -> Dict:
        """Calculate CSS styles for aircraft based on status"""
        aircraft['styles'] = {}

        # Determine criticality level
        has_nogo = any(job.get('restriction') == 'NO_GO' for job in aircraft.get('jobs', []))
        has_critical = any(job.get('restriction') == 'CRITICAL_LIMITS' for job in aircraft.get('jobs', []))

        if has_nogo:
            aircraft['styles']['header'] = self.style_mappings['critical']
            aircraft['criticalityLevel'] = 'CRITICAL'
        elif has_critical:
            aircraft['styles']['header'] = self.style_mappings['warning']
            aircraft['criticalityLevel'] = 'WARNING'
        else:
            aircraft['styles']['header'] = self.style_mappings['info']
            aircraft['criticalityLevel'] = 'NORMAL'

        # Remaining to Daily styling
        rd = aircraft.get('remainingToDaily')
        if rd and rd < 100:
            if rd < 50:
                aircraft['styles']['remaining'] = self.style_mappings['critical']
            else:
                aircraft['styles']['remaining'] = self.style_mappings['warning']
        else:
            aircraft['styles']['remaining'] = self.style_mappings['success']

        return aircraft

    def _calculate_slot_metrics(self, aircraft: Dict) -> Dict:
        """Calculate slot metrics and conflicts"""
        try:
            leta_str = aircraft.get('leta')
            letd_str = aircraft.get('letd')

            if not leta_str or not letd_str:
                aircraft['slotMetrics'] = {
                    'groundTime': 0,
                    'availableMinutes': 0,
                    'usedMinutes': 0,
                    'conflictPercentage': 0,
                    'hasConflict': False
                }
                return aircraft

            # Parse datetime strings
            try:
                leta = datetime.fromisoformat(str(leta_str))
            except:
                leta = datetime.strptime(str(leta_str), '%Y-%m-%d %H:%M:%S')

            try:
                letd = datetime.fromisoformat(str(letd_str))
            except:
                letd = datetime.strptime(str(letd_str), '%Y-%m-%d %H:%M:%S')

            # Calculate ground time
            ground_delta = letd - leta
            ground_minutes = int(ground_delta.total_seconds() / 60)

            # Calculate used time from jobs
            used_minutes = sum(
                job.get('estimatedDuration', 0) for job in aircraft.get('jobs', [])
            )

            # Calculate conflict
            conflict_percentage = (used_minutes / ground_minutes * 100) if ground_minutes > 0 else 0
            has_conflict = conflict_percentage > 100

            aircraft['slotMetrics'] = {
                'groundTime': ground_minutes,
                'availableMinutes': max(0, ground_minutes - used_minutes),
                'usedMinutes': used_minutes,
                'conflictPercentage': round(conflict_percentage, 1),
                'hasConflict': has_conflict
            }

            if has_conflict:
                aircraft['styles']['timeline'] = self.style_mappings['critical']
            elif conflict_percentage > 80:
                aircraft['styles']['timeline'] = self.style_mappings['warning']
            else:
                aircraft['styles']['timeline'] = self.style_mappings['success']

        except Exception as e:
            aircraft['slotMetrics'] = {'error': str(e)}

        return aircraft

    def _calculate_workload_distribution(self, aircraft: Dict) -> Dict:
        """Calculate workload distribution by job type"""
        jobs = aircraft.get('jobs', [])

        distribution = {
            'daily': len(aircraft.get('dailyJobs', [])),
            'oncall': len(aircraft.get('onCallJobs', [])),
            'scheduled': len(aircraft.get('scheduledJobs', []))
        }

        aircraft['jobDistribution'] = distribution
        return aircraft

    def generate_css_variables(self, aircraft_list: List[Dict]) -> str:
        """Generate CSS variables for frontend styling"""
        css_vars = ":root {\n"

        # Generate colors based on aircraft status
        critical_count = sum(1 for ac in aircraft_list if ac.get('criticalityLevel') == 'CRITICAL')
        warning_count = sum(1 for ac in aircraft_list if ac.get('criticalityLevel') == 'WARNING')

        css_vars += f"  --critical-aircraft-count: {critical_count};\n"
        css_vars += f"  --warning-aircraft-count: {warning_count};\n"

        # Generate color mappings
        for style_name, colors in self.style_mappings.items():
            css_vars += f"  --{style_name}-bg: {colors['bg']};\n"
            css_vars += f"  --{style_name}-border: {colors['border']};\n"
            css_vars += f"  --{style_name}-text: {colors['text']};\n"

        css_vars += "}\n"
        return css_vars

    def calculate_team_eligibility(self, team: Dict, job: Dict) -> Tuple[str, str]:
        """
        Calculate team eligibility for job assignment
        Returns: (eligibility_level, reason)
        eligibility_level: 'green', 'yellow', 'red'
        """
        reasons = []
        eligibility_score = 100

        # Check type rating
        required_type = job.get('acType', '')
        if required_type not in team.get('typeRatings', []):
            eligibility_score -= 40
            reasons.append(f"Missing {required_type} type rating")

        # Check authorizations for NO GO
        if job.get('restriction') == 'NO_GO':
            if 'CS' not in team.get('authorizations', []):
                eligibility_score -= 50
                reasons.append("Not authorized for NO-GO restrictions")

        # Check shift compatibility
        team_shift = team.get('shift', '')[0]  # Get A/B/C/D from A1/A2, etc.
        job_shift = job.get('shift', 'A')
        if team_shift != job_shift:
            eligibility_score -= 20
            reasons.append(f"Shift mismatch ({team_shift} vs {job_shift})")

        # Check workload
        team_workload = team.get('workload', 0)
        if team_workload > 100:
            eligibility_score -= 30
            reasons.append(f"High workload ({team_workload}%)")
        elif team_workload > 80:
            eligibility_score -= 15
            reasons.append(f"Moderate workload ({team_workload}%)")

        # Check availability
        unavailable = team.get('unavailableMembers', 0)
        total_members = len(team.get('members', [])) + 1  # +1 for leader
        if unavailable / total_members > 0.3:
            eligibility_score -= 25
            reasons.append(f"Team members unavailable ({unavailable}/{total_members})")

        # Determine eligibility level
        if eligibility_score >= 80:
            level = 'green'
        elif eligibility_score >= 60:
            level = 'yellow'
        else:
            level = 'red'

        reason = " | ".join(reasons) if reasons else "Fully eligible"
        return level, reason

    def generate_assignment_recommendations(self, teams: List[Dict], job: Dict) -> List[Dict]:
        """
        Generate ranked team recommendations for a job
        """
        recommendations = []

        for team in teams:
            eligibility, reason = self.calculate_team_eligibility(team, job)

            recommendation = {
                'teamId': team.get('id'),
                'teamName': team.get('teamName'),
                'leader': team.get('leader'),
                'eligibility': eligibility,
                'reason': reason,
                'currentWorkload': team.get('workload', 0),
                'members': len(team.get('members', []))
            }
            recommendations.append(recommendation)

        # Sort by eligibility (green > yellow > red) and then by workload
        eligibility_rank = {'green': 0, 'yellow': 1, 'red': 2}
        recommendations.sort(
            key=lambda x: (eligibility_rank[x['eligibility']], x['currentWorkload'])
        )

        return recommendations

    def calculate_daily_progress(self, aircrafts: List[Dict]) -> Dict:
        """Calculate daily progress metrics"""
        total_jobs = sum(len(ac.get('jobs', [])) for ac in aircrafts)
        assigned_jobs = sum(
            len([j for j in ac.get('jobs', []) if j.get('assignedTeam')])
            for ac in aircrafts
        )

        progress_percentage = (assigned_jobs / total_jobs * 100) if total_jobs > 0 else 0

        return {
            'totalJobs': total_jobs,
            'assignedJobs': assigned_jobs,
            'unassignedJobs': total_jobs - assigned_jobs,
            'progressPercentage': round(progress_percentage, 1),
            'progressStatus': self._get_progress_status(progress_percentage)
        }

    def _get_progress_status(self, percentage: float) -> str:
        """Determine progress status based on percentage"""
        if percentage >= 90:
            return 'EXCELLENT'
        elif percentage >= 70:
            return 'GOOD'
        elif percentage >= 50:
            return 'FAIR'
        else:
            return 'NEEDS_ATTENTION'

    def generate_slot_simulation(self, aircraft: Dict, additional_job: Dict = None) -> Dict:
        """
        Simulate slot with existing jobs and optionally an additional job
        """
        try:
            leta_str = aircraft.get('leta')
            letd_str = aircraft.get('letd')

            if not leta_str or not letd_str:
                return {'error': 'Invalid LETA/LETD'}

            # Parse datetime strings
            try:
                leta = datetime.fromisoformat(str(leta_str))
            except:
                leta = datetime.strptime(str(leta_str), '%Y-%m-%d %H:%M:%S')

            try:
                letd = datetime.fromisoformat(str(letd_str))
            except:
                letd = datetime.strptime(str(letd_str), '%Y-%m-%d %H:%M:%S')

            ground_minutes = int((letd - leta).total_seconds() / 60)

            # Calculate timeline
            jobs = aircraft.get('jobs', [])
            total_duration = sum(job.get('estimatedDuration', 0) for job in jobs)

            if additional_job:
                total_duration += additional_job.get('estimatedDuration', 0)

            # Calculate utilization
            utilization_percentage = (total_duration / ground_minutes * 100) if ground_minutes > 0 else 0

            # Determine conflict status
            conflict_status = 'SAFE'
            if utilization_percentage > 100:
                conflict_status = 'CRITICAL_OVERFLOW'
            elif utilization_percentage > 90:
                conflict_status = 'WARNING_TIGHT'
            elif utilization_percentage > 75:
                conflict_status = 'CAUTION'

            return {
                'groundTimeMinutes': ground_minutes,
                'usedTimeMinutes': total_duration,
                'availableTimeMinutes': max(0, ground_minutes - total_duration),
                'utilizationPercentage': round(utilization_percentage, 1),
                'conflictStatus': conflict_status,
                'canAddJob': utilization_percentage < 100,
                'slack': max(0, ground_minutes - total_duration)
            }

        except Exception as e:
            return {'error': str(e)}

    def export_to_csv(self, data: List[Dict], filename: str) -> bytes:
        """Export data to CSV format"""
        if not data:
            return b''

        # Get all keys from all dicts
        keys = set()
        for item in data:
            keys.update(item.keys())
        keys = sorted(list(keys))

        # Create CSV
        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=keys)
        writer.writeheader()
        writer.writerows(data)

        return output.getvalue().encode('utf-8')

    def export_to_json(self, data: Dict) -> str:
        """Export data to JSON format"""
        return json.dumps(data, indent=2, default=str)

    def batch_process_assignments(self, assignments: List[Dict]) -> Dict:
        """
        Process multiple assignments in batch
        Returns summary of all assignments
        """
        processed = []
        errors = []

        for assignment in assignments:
            try:
                # Validate assignment
                if not all(k in assignment for k in ['aircraftId', 'jobId', 'teamId']):
                    errors.append(f"Invalid assignment: missing fields")
                    continue

                processed.append({
                    'status': 'success',
                    'aircraftId': assignment['aircraftId'],
                    'jobId': assignment['jobId'],
                    'teamId': assignment['teamId'],
                    'assignedAt': datetime.now().isoformat()
                })
            except Exception as e:
                errors.append(f"Error processing assignment: {str(e)}")

        return {
            'totalProcessed': len(processed),
            'successful': len(processed),
            'failed': len(errors),
            'assignments': processed,
            'errors': errors if errors else None
        }
