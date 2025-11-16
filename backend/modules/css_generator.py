"""
CSS Generator Module - Generate CSS from data for frontend styling
Produces Tailwind CSS utility classes and inline styles
"""

from typing import Dict, List
import re

class CSSGenerator:
    """Generate CSS and styling utilities from data"""

    # Color palette
    COLORS = {
        'critical': {
            'light': '#fee2e2',
            'main': '#dc2626',
            'dark': '#7f1d1d',
            'tailwind': 'red'
        },
        'warning': {
            'light': '#fef3c7',
            'main': '#f59e0b',
            'dark': '#92400e',
            'tailwind': 'amber'
        },
        'success': {
            'light': '#d1fae5',
            'main': '#10b981',
            'dark': '#065f46',
            'tailwind': 'emerald'
        },
        'info': {
            'light': '#dbeafe',
            'main': '#3b82f6',
            'dark': '#1e3a8a',
            'tailwind': 'blue'
        },
        'neutral': {
            'light': '#f3f4f6',
            'main': '#9ca3af',
            'dark': '#374151',
            'tailwind': 'gray'
        }
    }

    def generate_aircraft_styles(self, aircraft: Dict) -> Dict:
        """Generate inline styles for aircraft card"""
        styles = {
            'container': {},
            'header': {},
            'timeline': {},
            'jobs': {}
        }

        # Determine status color
        criticality = aircraft.get('criticalityLevel', 'NORMAL')

        if criticality == 'CRITICAL':
            color_key = 'critical'
        elif criticality == 'WARNING':
            color_key = 'warning'
        else:
            color_key = 'info'

        color = self.COLORS[color_key]

        # Header styles
        styles['header'] = {
            'backgroundColor': color['light'],
            'borderLeft': f"4px solid {color['main']}",
            'padding': '1rem',
            'borderRadius': '0.5rem'
        }

        # Timeline slot styles
        slot_metrics = aircraft.get('slotMetrics', {})
        utilization = slot_metrics.get('conflictPercentage', 0)

        if utilization > 100:
            timeline_color = self.COLORS['critical']
        elif utilization > 80:
            timeline_color = self.COLORS['warning']
        else:
            timeline_color = self.COLORS['success']

        styles['timeline'] = {
            'backgroundColor': timeline_color['light'],
            'borderColor': timeline_color['main'],
            'height': '64px',
            'position': 'relative'
        }

        # Add progress bar
        progress_percentage = min(utilization, 100)
        styles['timeline']['progress'] = {
            'width': f"{progress_percentage}%",
            'backgroundColor': timeline_color['main'],
            'height': '100%',
            'transition': 'width 0.3s ease'
        }

        return styles

    def generate_job_row_classes(self, job: Dict) -> str:
        """Generate Tailwind CSS classes for job row"""
        classes = ['py-3', 'px-4', 'border-l-4', 'rounded', 'hover:bg-gray-50', 'transition']

        # Determine border color based on job type and restriction
        item_type = job.get('itemType', 'Daily')
        restriction = job.get('restriction')

        if item_type == 'On-Call':
            classes.extend(['border-l-red-500', 'bg-red-50'])
        elif restriction == 'NO_GO':
            classes.extend(['border-l-red-600', 'bg-red-100'])
        elif restriction == 'CRITICAL_LIMITS':
            classes.extend(['border-l-yellow-500', 'bg-yellow-50'])
        else:
            classes.extend(['border-l-blue-400', 'bg-white'])

        return ' '.join(classes)

    def generate_badge_classes(self, badge_type: str) -> str:
        """Generate Tailwind classes for badges"""
        badge_classes = {
            'critical': 'badge badge-error',
            'warning': 'badge badge-warning',
            'success': 'badge badge-success',
            'info': 'badge badge-info',
            'oncall': 'badge badge-error',
            'daily': 'badge badge-info',
            'scheduled': 'badge badge-secondary'
        }

        return badge_classes.get(badge_type, 'badge')

    def generate_status_badge(self, status: str, label: str = None) -> Dict:
        """Generate styled badge for status"""
        status_map = {
            'green': {'class': 'badge badge-success', 'text': '✓', 'title': 'Eligible'},
            'yellow': {'class': 'badge badge-warning', 'text': '~', 'title': 'Partial'},
            'red': {'class': 'badge badge-error', 'text': '✗', 'title': 'Not Eligible'}
        }

        config = status_map.get(status, status_map['red'])
        return {
            'className': config['class'],
            'symbol': config['text'],
            'title': config['title'],
            'label': label or config['title']
        }

    def generate_slot_bar_css(self, aircraft: Dict) -> Dict:
        """Generate CSS for slot simulation bar"""
        slot_metrics = aircraft.get('slotMetrics', {})

        if 'error' in slot_metrics:
            return {'error': slot_metrics['error']}

        total_time = slot_metrics.get('groundTime', 1)
        used_time = slot_metrics.get('usedTime', 0)
        utilization = (used_time / total_time * 100) if total_time > 0 else 0

        # Color based on utilization
        if utilization > 100:
            bar_color = self.COLORS['critical']['main']
            bg_color = self.COLORS['critical']['light']
        elif utilization > 80:
            bar_color = self.COLORS['warning']['main']
            bg_color = self.COLORS['warning']['light']
        else:
            bar_color = self.COLORS['success']['main']
            bg_color = self.COLORS['success']['light']

        return {
            'container': {
                'backgroundColor': bg_color,
                'borderColor': bar_color,
                'borderWidth': '1px',
                'borderRadius': '0.5rem',
                'height': '40px',
                'position': 'relative',
                'overflow': 'hidden'
            },
            'bar': {
                'backgroundColor': bar_color,
                'height': '100%',
                'width': f"{min(utilization, 100)}%",
                'transition': 'width 0.3s ease',
                'display': 'flex',
                'alignItems': 'center',
                'justifyContent': 'center',
                'color': 'white',
                'fontSize': '12px',
                'fontWeight': 'bold'
            },
            'label': {
                'position': 'absolute',
                'top': '50%',
                'left': '50%',
                'transform': 'translate(-50%, -50%)',
                'color': '#000',
                'fontSize': '12px',
                'fontWeight': 'bold',
                'zIndex': 10
            }
        }

    def generate_workload_indicator(self, workload_percentage: float) -> Dict:
        """Generate styling for workload indicator"""
        if workload_percentage > 100:
            color_key = 'critical'
        elif workload_percentage > 80:
            color_key = 'warning'
        elif workload_percentage > 50:
            color_key = 'info'
        else:
            color_key = 'success'

        color = self.COLORS[color_key]

        return {
            'color': color['main'],
            'backgroundColor': color['light'],
            'borderColor': color['main'],
            'percentage': workload_percentage,
            'className': f"progress progress-{color['tailwind']}",
            'status': self._get_workload_status(workload_percentage)
        }

    def _get_workload_status(self, percentage: float) -> str:
        """Get workload status string"""
        if percentage > 100:
            return 'OVERLOADED'
        elif percentage > 80:
            return 'HIGH'
        elif percentage > 50:
            return 'MODERATE'
        else:
            return 'LOW'

    def generate_timeline_tooltip(self, aircraft: Dict) -> str:
        """Generate tooltip text for timeline"""
        metrics = aircraft.get('slotMetrics', {})

        if 'error' in metrics:
            return "Unable to calculate timeline"

        ground = metrics.get('groundTime', 0)
        used = metrics.get('usedTime', 0)
        available = metrics.get('availableTime', 0)
        conflict = metrics.get('conflictPercentage', 0)

        tooltip = f"Ground Time: {ground}min\n"
        tooltip += f"Used: {used}min\n"
        tooltip += f"Available: {available}min\n"
        tooltip += f"Utilization: {conflict:.1f}%"

        if conflict > 100:
            tooltip += f"\n⚠️ OVERFLOW by {int(conflict - 100)}%"

        return tooltip

    def generate_global_css(self, data: Dict) -> str:
        """Generate global CSS for the entire page"""
        css = """
/* LMP Global Styles */

:root {
  --critical-bg: #fee2e2;
  --critical-border: #dc2626;
  --critical-text: #7f1d1d;

  --warning-bg: #fef3c7;
  --warning-border: #f59e0b;
  --warning-text: #92400e;

  --success-bg: #d1fae5;
  --success-border: #10b981;
  --success-text: #065f46;

  --info-bg: #dbeafe;
  --info-border: #3b82f6;
  --info-text: #1e3a8a;
}

.aircraft-critical {
  border-left: 4px solid var(--critical-border);
  background-color: var(--critical-bg);
}

.aircraft-warning {
  border-left: 4px solid var(--warning-border);
  background-color: var(--warning-bg);
}

.aircraft-info {
  border-left: 4px solid var(--info-border);
  background-color: var(--info-bg);
}

.job-oncall {
  border-left: 4px solid var(--critical-border);
  background-color: var(--critical-bg);
}

.timeline-slot {
  position: relative;
  height: 40px;
  border-radius: 0.5rem;
  overflow: hidden;
  transition: all 0.3s ease;
}

.timeline-slot.critical {
  border: 1px solid var(--critical-border);
  background-color: var(--critical-bg);
}

.timeline-slot.warning {
  border: 1px solid var(--warning-border);
  background-color: var(--warning-bg);
}

.timeline-slot.success {
  border: 1px solid var(--success-border);
  background-color: var(--success-bg);
}

.assignment-eligible-green {
  color: var(--success-border);
  font-weight: bold;
}

.assignment-eligible-yellow {
  color: var(--warning-border);
  font-weight: bold;
}

.assignment-eligible-red {
  color: var(--critical-border);
  font-weight: bold;
}

@keyframes pulse-critical {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.7;
  }
}

.animate-critical {
  animation: pulse-critical 1s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}
"""
        return css

    def generate_responsive_styles(self) -> str:
        """Generate responsive design styles"""
        css = """
/* Responsive Design */

@media (max-width: 768px) {
  .aircraft-header {
    flex-direction: column;
    gap: 0.5rem;
  }

  .timeline-slot {
    height: 30px;
  }

  .job-row {
    padding: 0.5rem;
  }
}

@media (max-width: 640px) {
  .filter-controls {
    grid-template-columns: 1fr;
  }

  .aircraft-header {
    gap: 0.25rem;
  }
}
"""
        return css
