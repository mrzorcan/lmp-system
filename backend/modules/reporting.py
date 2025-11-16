"""
Reporting Module endpoints
Generates various reports after task assignment
"""

from flask import Blueprint, request, jsonify, send_file
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
import io
from json import dumps

reporting_bp = Blueprint('reporting', __name__)

class ReportGenerator:
    """Generate reports in various formats"""

    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#0069a0'),
            spaceAfter=20
        )
        self.heading_style = ParagraphStyle(
            'CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#0069a0'),
            spaceAfter=12
        )

    def generate_aircraft_pack_pdf(self, aircraft_data):
        """Generate Aircraft Job Pack PDF"""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        story = []

        # Title
        story.append(Paragraph("AIRCRAFT JOB PACK REPORT", self.title_style))
        story.append(Spacer(1, 0.2 * inch))

        # Aircraft Info
        info_data = [
            ['Aircraft Tail:', aircraft_data.get('tail', 'N/A')],
            ['A/C Type:', aircraft_data.get('acType', 'N/A')],
            ['LETA:', aircraft_data.get('leta', 'N/A')],
            ['LETD:', aircraft_data.get('letd', 'N/A')],
            ['Remaining to Daily:', f"{aircraft_data.get('remainingToDaily', 'N/A')} hours"],
        ]

        info_table = Table(info_data, colWidths=[2 * inch, 4 * inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f3f4f6')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))

        story.append(info_table)
        story.append(Spacer(1, 0.3 * inch))

        # Jobs Section
        jobs_by_type = {
            'Daily Jobs': aircraft_data.get('dailyJobs', []),
            'On-Call Requests': aircraft_data.get('onCallJobs', []),
            'Scheduled Maintenance': aircraft_data.get('scheduledJobs', [])
        }

        for job_type, jobs in jobs_by_type.items():
            if jobs:
                story.append(Paragraph(job_type, self.heading_style))

                job_data = []
                for job in jobs:
                    job_data.append([
                        job.get('description', ''),
                        job.get('ata', ''),
                        f"{job.get('estimatedDuration', 0)} min",
                        job.get('assignedTeam', {}).get('leader', 'Unassigned') if job.get('assignedTeam') else 'Unassigned'
                    ])

                job_table = Table(job_data, colWidths=[2.5 * inch, 1 * inch, 1 * inch, 1.5 * inch])
                job_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e5e7eb')),
                    ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey),
                ]))

                story.append(job_table)
                story.append(Spacer(1, 0.2 * inch))

        # Footer
        story.append(Spacer(1, 0.3 * inch))
        story.append(Paragraph(f"<i>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</i>",
                              self.styles['Normal']))

        doc.build(story)
        buffer.seek(0)
        return buffer

    def generate_team_workplan_pdf(self, team_data):
        """Generate Team Daily Work Plan PDF"""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        story = []

        # Title
        story.append(Paragraph("TEAM DAILY WORK PLAN", self.title_style))
        story.append(Spacer(1, 0.2 * inch))

        # Team Info
        team_info = [
            ['Team Leader:', team_data.get('leader', 'N/A')],
            ['Team Members:', ', '.join(team_data.get('members', []))],
            ['Shift:', team_data.get('shift', 'N/A')],
            ['Type Ratings:', ', '.join(team_data.get('typeRatings', []))],
        ]

        team_table = Table(team_info, colWidths=[2 * inch, 4 * inch])
        team_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f3f4f6')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))

        story.append(team_table)
        story.append(Spacer(1, 0.3 * inch))

        # Assigned Aircrafts
        story.append(Paragraph("ASSIGNED AIRCRAFT", self.heading_style))

        aircraft_data = team_data.get('assignedAircrafts', [])
        if aircraft_data:
            ac_table_data = []
            for ac in aircraft_data:
                ac_table_data.append([
                    ac.get('tail', ''),
                    ac.get('acType', ''),
                    str(ac.get('taskCount', 0)),
                    ac.get('estimatedTime', '')
                ])

            ac_table = Table(ac_table_data, colWidths=[1.5 * inch, 1.5 * inch, 1 * inch, 2 * inch])
            ac_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e5e7eb')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey),
            ]))

            story.append(ac_table)
        else:
            story.append(Paragraph("No aircrafts assigned", self.styles['Normal']))

        story.append(Spacer(1, 0.3 * inch))
        story.append(Paragraph(f"<i>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</i>",
                              self.styles['Normal']))

        doc.build(story)
        buffer.seek(0)
        return buffer

    def generate_supervisor_overview(self, station_data):
        """Generate Supervisor Overview Report JSON"""
        report = {
            'title': 'SUPERVISOR OVERVIEW REPORT',
            'station': station_data.get('station', 'Unknown'),
            'generatedAt': datetime.now().isoformat(),
            'summary': {
                'totalAircrafts': station_data.get('totalAircrafts', 0),
                'totalJobs': station_data.get('totalJobs', 0),
                'jobsByType': station_data.get('jobsByType', {}),
                'assignedJobs': station_data.get('assignedJobs', 0),
                'unassignedJobs': station_data.get('unassignedJobs', 0)
            },
            'slotRiskMatrix': {
                'critical': station_data.get('slotRiskCritical', 0),
                'warning': station_data.get('slotRiskWarning', 0),
                'normal': station_data.get('slotRiskNormal', 0)
            },
            'teamInfo': {
                'busiest': station_data.get('busiestTeam', 'N/A'),
                'busyWorkload': station_data.get('busyWorkload', 0),
                'lightest': station_data.get('lightestTeam', 'N/A'),
                'lightWorkload': station_data.get('lightWorkload', 0)
            },
            'progressMetrics': {
                'midDayProgress': station_data.get('midDayProgress', 0),
                'endOfDayProgress': station_data.get('endOfDayProgress', 0)
            }
        }
        return report

@reporting_bp.route('/aircraft-pack/<aircraft_id>/pdf', methods=['GET'])
def get_aircraft_pack_pdf(aircraft_id):
    """Download aircraft pack report as PDF"""
    try:
        # Get aircraft data (should be passed from frontend or database)
        # For now, returning JSON response
        return jsonify({
            'message': 'PDF generation endpoint - implement with actual aircraft data'
        }), 200

    except Exception as e:
        return jsonify({'error': 'PDF generation failed', 'message': str(e)}), 500

@reporting_bp.route('/team-workplan/<team_id>/pdf', methods=['GET'])
def get_team_workplan_pdf(team_id):
    """Download team work plan report as PDF"""
    try:
        return jsonify({
            'message': 'PDF generation endpoint - implement with actual team data'
        }), 200

    except Exception as e:
        return jsonify({'error': 'PDF generation failed', 'message': str(e)}), 500

@reporting_bp.route('/supervisor-overview', methods=['POST'])
def generate_supervisor_report():
    """Generate supervisor overview report"""
    try:
        payload = request.get_json()
        generator = ReportGenerator()
        report = generator.generate_supervisor_overview(payload)

        return jsonify({
            'status': 'success',
            'report': report
        }), 200

    except Exception as e:
        return jsonify({'error': 'Report generation failed', 'message': str(e)}), 500

@reporting_bp.route('/export/<format>', methods=['POST'])
def export_report(format):
    """Export report in specified format (json, pdf, csv)"""
    try:
        payload = request.get_json()
        report_type = payload.get('reportType')
        data = payload.get('data')

        if format == 'json':
            return jsonify(data), 200

        elif format == 'pdf':
            generator = ReportGenerator()
            if report_type == 'aircraft_pack':
                buffer = generator.generate_aircraft_pack_pdf(data)
                return send_file(buffer, mimetype='application/pdf',
                                as_attachment=True, download_name='aircraft_pack.pdf')
            elif report_type == 'team_workplan':
                buffer = generator.generate_team_workplan_pdf(data)
                return send_file(buffer, mimetype='application/pdf',
                                as_attachment=True, download_name='team_workplan.pdf')

        else:
            return jsonify({'error': f'Unsupported format: {format}'}), 400

    except Exception as e:
        return jsonify({'error': 'Export failed', 'message': str(e)}), 500
