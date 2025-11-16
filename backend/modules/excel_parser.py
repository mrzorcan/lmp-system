"""
Excel parser for LMP data processing
Handles job type detection, AC normalization, schedule detection, and restriction detection
"""

from openpyxl import load_workbook
import xlrd
from datetime import datetime, timedelta
import re
from html.parser import HTMLParser
import io

class ExcelParser:
    def __init__(self, file_path):
        self.file_path = file_path
        self.data = None
        self.aircrafts = {}

    def parse(self):
        """Parse Excel file and return processed data"""
        try:
            # Try to load with openpyxl first (for .xlsx files)
            try:
                wb = load_workbook(self.file_path)
                ws = wb.active
                return self._parse_openpyxl(ws)
            except Exception as e:
                # Check if it's an HTML file (exported as .xls)
                try:
                    with open(self.file_path, 'r', encoding='utf-8') as f:
                        content = f.read(100)
                        if '<html' in content.lower() or '<table' in content.lower():
                            return self._parse_html()
                except:
                    pass

                # Try xlrd for .xls files
                if ".xls" in str(e).lower():
                    return self._parse_xlrd()
                else:
                    raise

        except Exception as e:
            raise Exception(f"Error parsing Excel file: {str(e)}")

    def _parse_openpyxl(self, ws):
        """Parse using openpyxl (for .xlsx files)"""
        # Get headers from first row
        headers = []
        for cell in ws[1]:
            headers.append(str(cell.value).strip().lower() if cell.value else '')

        # Process each row
        for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            if all(cell is None for cell in row):
                continue

            row_dict = {}
            for col_idx, value in enumerate(row):
                if col_idx < len(headers):
                    row_dict[headers[col_idx]] = value

            self._process_row(row_dict, row_idx)

        return self._format_output()

    def _parse_xlrd(self):
        """Parse using xlrd (for .xls files)"""
        try:
            workbook = xlrd.open_workbook(self.file_path)
            worksheet = workbook.sheet_by_index(0)

            # Get headers from first row
            headers = []
            for col_idx in range(worksheet.ncols):
                cell_value = worksheet.cell_value(0, col_idx)
                headers.append(str(cell_value).strip().lower() if cell_value else '')

            # Process each row
            for row_idx in range(1, worksheet.nrows):
                row_dict = {}
                for col_idx in range(worksheet.ncols):
                    value = worksheet.cell_value(row_idx, col_idx)
                    if col_idx < len(headers):
                        row_dict[headers[col_idx]] = value if value else None

                self._process_row(row_dict, row_idx + 1)

            return self._format_output()
        except Exception as e:
            raise Exception(f"Error parsing .xls file: {str(e)}")

    def _parse_html(self):
        """Parse HTML file (exported Excel as HTML)"""
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract table data
            table_parser = HTMLTableParser()
            table_parser.feed(content)
            tables = table_parser.get_tables()

            if not tables:
                raise Exception("No tables found in HTML file")

            # Use the first table
            rows = tables[0]
            if len(rows) < 1:
                raise Exception("Table is empty")

            # Get headers from first row - keep both original and normalized
            raw_headers = [str(h).strip() for h in rows[0]]
            headers = [h.lower() for h in raw_headers]

            # Process each data row
            for row_idx, row_data in enumerate(rows[1:], start=2):
                row_dict = {}
                for col_idx, value in enumerate(row_data):
                    if col_idx < len(headers):
                        row_dict[headers[col_idx]] = value if value else None
                        # Also add with original header name for backward compatibility
                        row_dict[raw_headers[col_idx].lower()] = value if value else None

                self._process_row(row_dict, row_idx)

            return self._format_output()
        except Exception as e:
            raise Exception(f"Error parsing HTML file: {str(e)}")

    def _process_row(self, row, row_index):
        """Process individual row from Excel"""
        # Get aircraft info
        ac_tail = self._normalize_ac(row.get('ac', ''))
        if not ac_tail:
            return

        # Initialize aircraft entry if not exists
        if ac_tail not in self.aircrafts:
            # Get arrival and departure info
            arrival = str(row.get('arr.', row.get('arrival', '')))
            departure = str(row.get('dep.', row.get('departure', '')))

            # Calculate ground time from SCHEDULE START/END
            schedule_start = row.get('schedule start', '')
            schedule_end = row.get('schedule end', '')
            ground_time = self._calculate_ground_time(schedule_start, schedule_end)

            self.aircrafts[ac_tail] = {
                'id': ac_tail,
                'tail': ac_tail,
                'acType': str(row.get('a/c type', 'Unknown')),
                'station': str(row.get('pln. sta.', row.get('station', ''))),
                'unit': str(row.get('unit', '')),
                'shift': str(row.get('shift', '')),
                'subShift': str(row.get('sub-shift', '')),
                'leta': arrival,
                'letd': departure,
                'parkPosition': str(row.get('pos.', '')),
                'remainingToDaily': self._parse_remaining_daily(row.get('remain time to daily', '')),
                'dailyJobs': [],
                'onCallJobs': [],
                'scheduledJobs': [],
                'jobs': [],
                'date': self._parse_date(row.get('date', '')),
                'groundTime': ground_time,
                'slotConflict': False
            }

        # Parse job type
        job_type = self._detect_job_type(row)

        # Create job object
        # Build description from available fields
        wo_tc = str(row.get('wo/tc', '')).strip()
        item_desc = str(row.get('item desc.', '')).strip()
        description_field = str(row.get('description', '')).strip()
        work_order = str(row.get('work order', '')).strip()

        # Combine descriptions: use both WO/TC and ITEM DESC if available
        description_parts = []
        if wo_tc:
            description_parts.append(wo_tc)
        if item_desc and item_desc != wo_tc:  # Avoid duplication
            description_parts.append(item_desc)
        if not description_parts:
            if description_field:
                description_parts.append(description_field)
            elif work_order:
                description_parts.append(work_order)

        combined_description = ' | '.join(description_parts) if description_parts else ''

        # Get schedule start/end with fallback to maintenance schedule
        schedule_start = str(row.get('schedule start', '')).strip()
        schedule_end = str(row.get('schedule end', '')).strip()

        # If schedule start/end are empty, use maintenance schedule as fallback
        if not schedule_start:
            schedule_start = str(row.get('maintenance schedule start', '')).strip()
        if not schedule_end:
            schedule_end = str(row.get('maintenance schedule end', '')).strip()

        job = {
            'id': f"{ac_tail}_{row_index}",
            'itemType': job_type,
            'aircraftId': ac_tail,
            'description': combined_description,
            'ata': str(row.get('ata', '')),
            'priority': self._parse_priority(row.get('priority', '')),
            'restriction': self._detect_restriction(row),
            'scheduleStart': schedule_start,
            'scheduleEnd': schedule_end,
            'maintenanceScheduleStart': str(row.get('maintenance schedule start', '')).strip(),
            'maintenanceScheduleEnd': str(row.get('maintenance schedule end', '')).strip(),
            'estimatedDuration': self._parse_duration(row.get('duration', row.get('estimated duration', '')) or 30),
            'assignedTeam': None,
            'assignedBy': None,
            'assignedAt': None
        }

        # Add job to appropriate category
        ac_data = self.aircrafts[ac_tail]
        if job_type == 'Daily':
            ac_data['dailyJobs'].append(job)
        elif job_type == 'On-Call':
            ac_data['onCallJobs'].append(job)
        else:  # Scheduled
            ac_data['scheduledJobs'].append(job)

        ac_data['jobs'].append(job)

    def _normalize_ac(self, ac_value):
        """Normalize aircraft tail number"""
        if not ac_value:
            return None
        ac_str = str(ac_value).strip().upper()
        # Remove common prefixes
        ac_str = re.sub(r'^TC-|^N-', '', ac_str)
        return ac_str if ac_str else None

    def _detect_job_type(self, row):
        """Detect job type from row data"""
        description = str(row.get('description', '')).upper() + str(row.get('work order', '')).upper()

        # Check for On-Call indicators
        oncall_keywords = ['ONCALL', 'ON CALL', 'ON-CALL', 'UNPLANNED', 'AOG', 'FAULT', 'REQUEST']
        for keyword in oncall_keywords:
            if keyword in description:
                return 'On-Call'

        # Check for Daily indicators
        daily_keywords = ['DAILY', 'CHECK', 'ROUTINE', 'INSPECTION']
        for keyword in daily_keywords:
            if keyword in description:
                return 'Daily'

        # Default to Scheduled
        return 'Scheduled'

    def _detect_restriction(self, row):
        """Detect NO GO or CRITICAL LIMITS from row"""
        description = str(row.get('description', '')).upper()
        restriction = str(row.get('restriction', '')).upper()

        if 'NO GO' in description or 'NO GO' in restriction or 'NO-GO' in restriction:
            return 'NO_GO'
        elif 'CRITICAL' in description or 'CRITICAL' in restriction:
            return 'CRITICAL_LIMITS'
        return None

    def _parse_remaining_daily(self, rd_value):
        """Parse remaining to daily hours"""
        if not rd_value:
            return None
        try:
            value = float(rd_value)
            return int(value)
        except:
            return None

    def _parse_priority(self, priority_value):
        """Parse priority level"""
        if not priority_value:
            return 3  # Default medium priority
        try:
            return int(priority_value)
        except:
            return 3

    def _parse_duration(self, duration_value):
        """Parse estimated duration in minutes"""
        if not duration_value:
            return 30
        try:
            return int(float(duration_value))
        except:
            return 30

    def _parse_date(self, date_value):
        """Parse date"""
        if not date_value:
            return datetime.now().strftime('%Y-%m-%d')
        try:
            if isinstance(date_value, datetime):
                return date_value.strftime('%Y-%m-%d')
            return str(date_value)
        except:
            return datetime.now().strftime('%Y-%m-%d')

    def _calculate_ground_time(self, leta, letd):
        """Calculate ground time between LETA and LETD"""
        try:
            if not leta or not letd:
                return 'Unknown'

            # Parse times
            if isinstance(leta, datetime):
                leta_time = leta
            else:
                leta_str = str(leta).strip()
                # Try Turkish format first (DD.MM.YYYY HH:MM)
                try:
                    leta_time = datetime.strptime(leta_str, '%d.%m.%Y %H:%M')
                except:
                    # Try ISO format
                    leta_time = datetime.fromisoformat(leta_str)

            if isinstance(letd, datetime):
                letd_time = letd
            else:
                letd_str = str(letd).strip()
                # Try Turkish format first (DD.MM.YYYY HH:MM)
                try:
                    letd_time = datetime.strptime(letd_str, '%d.%m.%Y %H:%M')
                except:
                    # Try ISO format
                    letd_time = datetime.fromisoformat(letd_str)

            delta = letd_time - leta_time
            hours = int(delta.total_seconds() / 3600)
            minutes = int((delta.total_seconds() % 3600) / 60)
            return f"{hours}h {minutes}m"
        except:
            return 'Unknown'

    def _format_output(self):
        """Format output as required by frontend"""
        return {
            'aircrafts': list(self.aircrafts.values()),
            'totalAircrafts': len(self.aircrafts),
            'totalJobs': sum(len(ac['jobs']) for ac in self.aircrafts.values()),
            'jobsByType': {
                'daily': sum(len(ac['dailyJobs']) for ac in self.aircrafts.values()),
                'oncall': sum(len(ac['onCallJobs']) for ac in self.aircrafts.values()),
                'scheduled': sum(len(ac['scheduledJobs']) for ac in self.aircrafts.values())
            }
        }

    def validate_assignments(self, aircraft_id, job_id, team_data):
        """Validate team eligibility for job assignment"""
        # Get aircraft and job
        aircraft = self.aircrafts.get(aircraft_id)
        if not aircraft:
            return False, "Aircraft not found"

        job = next((j for j in aircraft['jobs'] if j['id'] == job_id), None)
        if not job:
            return False, "Job not found"

        # Validate restrictions
        if job['restriction'] == 'NO_GO' and not team_data.get('hasNoGoAuth'):
            return False, "Team not authorized for NO-GO restrictions"

        # Validate type ratings
        required_type = aircraft['acType']
        if required_type not in team_data.get('typeRatings', []):
            return False, f"Team doesn't have {required_type} type rating"

        return True, "Valid"


class HTMLTableParser(HTMLParser):
    """Parse HTML tables into list of rows"""
    def __init__(self):
        super().__init__()
        self.tables = []
        self.current_table = []
        self.current_row = []
        self.current_cell = []
        self.in_table = False
        self.in_row = False
        self.in_cell = False

    def handle_starttag(self, tag, attrs):
        if tag == 'table':
            self.in_table = True
            self.current_table = []
        elif tag in ['tr'] and self.in_table:
            self.in_row = True
            self.current_row = []
        elif tag in ['td', 'th'] and self.in_row:
            self.in_cell = True
            self.current_cell = []

    def handle_endtag(self, tag):
        if tag == 'table' and self.in_table:
            if self.current_table:
                self.tables.append(self.current_table)
            self.in_table = False
        elif tag == 'tr' and self.in_row:
            if self.current_row:
                self.current_table.append(self.current_row)
            self.in_row = False
        elif tag in ['td', 'th'] and self.in_cell:
            cell_data = ''.join(self.current_cell).strip()
            self.current_row.append(cell_data)
            self.in_cell = False

    def handle_data(self, data):
        if self.in_cell:
            self.current_cell.append(data)

    def get_tables(self):
        return self.tables
