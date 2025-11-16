"""
CSV parser for shift management and personnel data
Handles team roster parsing and personnel details
"""

import csv
from collections import defaultdict

class CSVParser:
    def __init__(self, file_path):
        self.file_path = file_path
        self.personnel_list = []
        self.teams_by_shift = defaultdict(list)

    def parse(self):
        """Parse CSV file and return processed personnel and teams data"""
        try:
            with open(self.file_path, 'r', encoding='utf-8-sig') as f:
                # Read CSV with custom fieldnames to handle spaces
                reader = csv.DictReader(f, delimiter=';')

                # Clean up fieldnames to remove whitespace
                if reader.fieldnames:
                    reader.fieldnames = [name.strip() for name in reader.fieldnames]

                # Group by staff to deduplicate and consolidate skills
                staff_dict = {}

                for row in reader:
                    # Clean row keys to handle spaces
                    clean_row = {k.strip(): v for k, v in row.items()}

                    register_id = clean_row.get('REGISTER_ID', '').strip()
                    staff_name = clean_row.get('STAFF_NAME', '').strip()

                    if not register_id or not staff_name:
                        continue

                    # Initialize staff entry if not exists
                    if register_id not in staff_dict:
                        staff_dict[register_id] = {
                            'registerId': register_id,
                            'name': staff_name,
                            'department': clean_row.get('DEPARTMENT_NAME', '').strip(),
                            'location': clean_row.get('LOCATION_NAME', '').strip(),
                            'shift': clean_row.get('SHIFT_NAME', '').strip(),
                            'subShift': clean_row.get('SUB_SHIFT_NAME', '').strip(),
                            'typeRatings': set(),
                            'engines': set(),
                            'authorizations': set(),
                            'masterSkills': [],
                            'secondarySkills': [],
                        }

                    staff = staff_dict[register_id]

                    # Collect aircraft type and engine information
                    ac_type = clean_row.get('AC_TYPE', '').strip()
                    if ac_type:
                        staff['typeRatings'].add(ac_type)

                    ac_series = clean_row.get('AC_SERIES', '').strip()
                    if ac_series:
                        staff['engines'].add(ac_series)

                    # Collect authorization levels
                    auth_level = clean_row.get('AUTHORIZATION_LEVEL', '').strip()
                    if auth_level:
                        staff['authorizations'].add(auth_level)

                    # Collect skills
                    master_skill = clean_row.get('MASTER_SKILL', '').strip()
                    if master_skill and master_skill.lower() != 'false':
                        staff['masterSkills'].append(master_skill)

                    secondary_skill = clean_row.get('SECONDARY_SKILL', '').strip()
                    if secondary_skill and secondary_skill.lower() != 'false':
                        staff['secondarySkills'].append(secondary_skill)

                # Convert sets to lists and create personnel list
                for register_id, staff_data in staff_dict.items():
                    personnel = {
                        'id': register_id,
                        'registerId': staff_data['registerId'],
                        'name': staff_data['name'],
                        'department': staff_data['department'],
                        'location': staff_data['location'],
                        'shift': staff_data['shift'],
                        'subShift': staff_data['subShift'],
                        'typeRatings': list(staff_data['typeRatings']),
                        'engines': list(staff_data['engines']),
                        'authorizations': list(staff_data['authorizations']),
                        'masterSkills': list(set(staff_data['masterSkills'])),
                        'secondarySkills': list(set(staff_data['secondarySkills'])),
                        'role': self._determine_role(staff_data['department']),
                        'status': 'Present',
                        'workload': 0,
                        'activeJobCount': 0,
                        'expectedFinishTime': None,
                        'slotRiskFlag': False,
                        'eligibility': {
                            'operation': True,
                            'maintenance': True,
                            'noGoEligible': 'CS' in staff_data['authorizations']
                        },
                        'notes': ''
                    }

                    self.personnel_list.append(personnel)

                    # Group by shift
                    shift_key = f"{staff_data['shift']}_{staff_data['subShift']}"
                    self.teams_by_shift[shift_key].append(personnel)

                return self._format_output()

        except Exception as e:
            raise Exception(f"Error parsing CSV file: {str(e)}")

    def _determine_role(self, department):
        """Determine role based on department"""
        dept_lower = department.lower()

        if 'avionic' in dept_lower:
            return 'Avionic Technician'
        elif 'mechanic' in dept_lower:
            return 'Line Mechanic'
        elif 'cabin' in dept_lower:
            return 'Cabin Technician'
        else:
            return 'Technician'

    def _format_output(self):
        """Format output as required"""
        # Create teams for each shift/sub-shift
        teams = []
        team_id = 1

        for shift_key, personnel in self.teams_by_shift.items():
            if personnel:  # Only if shift has personnel
                shift_parts = shift_key.split('_')
                shift = shift_parts[0] if len(shift_parts) > 0 else 'Unknown'
                sub_shift = shift_parts[1] if len(shift_parts) > 1 else 'Unknown'

                # Use first personnel as leader for the shift
                leader = personnel[0]

                team = {
                    'id': team_id,
                    'teamName': f"Shift {shift}-{sub_shift}",
                    'leader': leader['name'],
                    'leaderId': leader['id'],
                    'members': [p['id'] for p in personnel],
                    'shift': shift,
                    'subShift': sub_shift,
                    'type': 'mixed',
                    'totalMembers': len(personnel),
                    'workload': 0,
                    'activeJobs': 0,
                    'typeRatings': self._consolidate_type_ratings(personnel),
                    'authorizations': self._consolidate_authorizations(personnel),
                    'createdAt': None
                }

                teams.append(team)
                team_id += 1

        return {
            'personnel': self.personnel_list,
            'teams': teams,
            'totalPersonnel': len(self.personnel_list),
            'totalTeams': len(teams),
            'totalShifts': len(self.teams_by_shift),
            'summary': {
                'byDepartment': self._count_by_field('department'),
                'byShift': self._count_by_field('shift'),
                'byLocation': self._count_by_field('location'),
                'hasNoGoAuth': sum(1 for p in self.personnel_list if p['eligibility']['noGoEligible'])
            }
        }

    def _consolidate_type_ratings(self, personnel_list):
        """Consolidate unique type ratings from personnel list"""
        ratings = set()
        for person in personnel_list:
            ratings.update(person['typeRatings'])
        return list(ratings)

    def _consolidate_authorizations(self, personnel_list):
        """Consolidate unique authorizations from personnel list"""
        auths = set()
        for person in personnel_list:
            auths.update(person['authorizations'])
        return list(auths)

    def _count_by_field(self, field):
        """Count personnel by a specific field"""
        counts = defaultdict(int)
        for person in self.personnel_list:
            value = person.get(field, 'Unknown')
            if value:
                counts[value] += 1
        return dict(counts)
