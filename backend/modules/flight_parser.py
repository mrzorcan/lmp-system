"""
Flight data parser for LMP
Parses flight schedule data and integrates with aircraft operations
"""

from openpyxl import load_workbook
from datetime import datetime, timedelta
import re


class FlightParser:
    def __init__(self, file_path):
        self.file_path = file_path
        self.flights = []
        
    def parse(self):
        """Parse flight schedule Excel file"""
        try:
            wb = load_workbook(self.file_path)
            ws = wb.active
            
            # Find header row (usually row 10 in FlightsList format)
            header_row = self._find_header_row(ws)
            if not header_row:
                raise Exception("Could not find header row in flight data")
            
            # Get headers
            headers = []
            for cell in ws[header_row]:
                headers.append(str(cell.value).strip().lower() if cell.value else '')
            
            # Parse data rows
            for row in ws.iter_rows(min_row=header_row + 1, values_only=True):
                if all(cell is None for cell in row):
                    continue
                    
                row_dict = {}
                for col_idx, value in enumerate(row):
                    if col_idx < len(headers) and headers[col_idx]:
                        row_dict[headers[col_idx]] = value
                
                flight = self._process_flight_row(row_dict)
                if flight:
                    self.flights.append(flight)
            
            return self._format_output()
            
        except Exception as e:
            raise Exception(f"Error parsing flight file: {str(e)}")
    
    def _find_header_row(self, ws):
        """Find the row containing column headers"""
        # Look for row containing 'Reg' or 'Flight' column
        for row_idx in range(1, min(15, ws.max_row + 1)):
            row_data = [cell.value for cell in ws[row_idx]]
            row_str = ' '.join([str(v).lower() for v in row_data if v])
            if 'reg' in row_str and 'flight' in row_str:
                return row_idx
        return None
    
    def _process_flight_row(self, row):
        """Process individual flight row"""
        try:
            # Extract aircraft registration
            reg = self._normalize_registration(row.get('reg', ''))
            if not reg:
                return None
            
            # Get flight details
            flight_number = str(row.get('flight', '')).strip()
            prev_flight = str(row.get('prev. flight', '')).strip()
            
            # Get arrival details
            prev_from = str(row.get('prev. from', '')).strip()
            prev_eta = str(row.get('prev. eta', '')).strip()
            
            # Get departure details
            to_dest = str(row.get('to (s)', row.get('to', ''))).strip()
            letd = str(row.get('letd', '')).strip()
            dep_stand = str(row.get('depstand', row.get('stand', ''))).strip()
            
            # Get date
            ldate = str(row.get('ldate', '')).strip()
            
            # Get state
            state = str(row.get('state', '')).strip().upper()
            
            return {
                'registration': reg,
                'flightNumber': flight_number,
                'previousFlight': prev_flight,
                'from': prev_from,
                'to': to_dest,
                'eta': prev_eta,
                'etd': letd,
                'stand': dep_stand,
                'date': ldate,
                'state': state,
                'arrivalTime': self._parse_time(prev_eta, ldate, convert_to_gmt3=True),  # ETA: GMT+3
                'departureTime': self._parse_time(letd, ldate, convert_to_gmt3=False)   # ETD: GMT
            }
            
        except Exception as e:
            print(f"Error processing flight row: {e}")
            return None
    
    def _normalize_registration(self, reg_value):
        """Normalize aircraft registration"""
        if not reg_value:
            return None
        reg_str = str(reg_value).strip().upper()
        # Remove 'TC-' prefix if present
        reg_str = re.sub(r'^TC-?', '', reg_str)
        return reg_str if reg_str else None
    
    def _parse_time(self, time_str, date_str, convert_to_gmt3=False):
        """Parse time string with date, optionally convert from GMT to GMT+3 (Turkey time)"""
        try:
            if not time_str or not date_str:
                return None
            
            # Convert to string and check if empty
            time_str = str(time_str).strip()
            date_str = str(date_str).strip()
            
            if not time_str or not date_str or time_str == 'nan' or date_str == 'nan':
                return None
            
            # Handle asterisk for next day
            next_day = False
            if '*' in time_str:
                next_day = True
                time_str = time_str.replace('*', '').strip()
            
            # Parse date - handle both MM-DD and YYYY-MM-DD formats
            try:
                # Try YYYY-MM-DD format first
                date_obj = datetime.strptime(date_str, '%Y-%m-%d')
            except ValueError:
                try:
                    # Try MM-DD format
                    date_obj = datetime.strptime(date_str, '%m-%d')
                    # Use current year
                    date_obj = date_obj.replace(year=datetime.now().year)
                except ValueError:
                    return None
            
            # Parse time
            if ':' in time_str:
                hour, minute = time_str.split(':')
                time_obj = date_obj.replace(hour=int(hour), minute=int(minute))
                
                # Add one day if marked with asterisk
                if next_day:
                    time_obj = time_obj + timedelta(days=1)
                
                # Convert from GMT to GMT+3 only for arrival times (ETA)
                if convert_to_gmt3:
                    time_obj = time_obj + timedelta(hours=3)
                
                return time_obj.strftime('%d.%m.%Y %H:%M')
            
            return None
            
        except Exception as e:
            print(f"Error parsing time: {e}")
            return None
    
    def _format_output(self):
        """Format output for integration"""
        # Group flights by aircraft registration
        aircraft_flights = {}
        for flight in self.flights:
            reg = flight['registration']
            if reg not in aircraft_flights:
                aircraft_flights[reg] = []
            aircraft_flights[reg].append(flight)
        
        return {
            'flights': self.flights,
            'aircraftFlights': aircraft_flights,
            'totalFlights': len(self.flights),
            'totalAircraft': len(aircraft_flights)
        }
    
    def get_aircraft_schedule(self, registration):
        """Get flight schedule for specific aircraft"""
        reg_normalized = self._normalize_registration(registration)
        return [f for f in self.flights if f['registration'] == reg_normalized]
