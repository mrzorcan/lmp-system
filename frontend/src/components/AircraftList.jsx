import { useState } from 'react'
import AircraftCard from './AircraftCard'

function AircraftList({ aircrafts, teams, filters, onAssign, onAddOnCall }) {
  const [expandedAircraft, setExpandedAircraft] = useState(new Set())

  const toggleExpand = (aircraftId) => {
    const newExpanded = new Set(expandedAircraft)
    if (newExpanded.has(aircraftId)) {
      newExpanded.delete(aircraftId)
    } else {
      newExpanded.add(aircraftId)
    }
    setExpandedAircraft(newExpanded)
  }

  // Apply filters and sorting
  let filteredAircrafts = aircrafts.filter(ac => {
    if (filters.station && ac.station !== filters.station) return false
    if (filters.unit && ac.unit !== filters.unit) return false
    if (filters.shift && ac.shift !== filters.shift) return false
    if (filters.subShift && ac.subShift !== filters.subShift) return false
    if (filters.date && ac.date !== filters.date) return false
    return true
  })

  // Sort aircrafts
  filteredAircrafts.sort((a, b) => {
    switch (filters.sortBy) {
      case 'ac':
        return a.tail.localeCompare(b.tail)
      case 'schedule_start':
        return new Date(a.scheduleStart) - new Date(b.scheduleStart)
      case 'priority':
        return b.priority - a.priority
      case 'remaining_daily':
        return (a.remainingToDaily || Infinity) - (b.remainingToDaily || Infinity)
      default:
        return 0
    }
  })

  return (
    <div className="space-y-4 aircraft-list-container p-4 rounded-lg">
      <div className="text-base font-semibold opacity-75">
        Showing {filteredAircrafts.length} aircraft(s)
      </div>

      {filteredAircrafts.length === 0 ? (
        <div className="card bg-base-200 shadow">
          <div className="card-body text-center">
            <p className="opacity-50">No aircrafts match the selected filters</p>
          </div>
        </div>
      ) : (
        filteredAircrafts.map(aircraft => (
          <AircraftCard
            key={aircraft.id}
            aircraft={aircraft}
            teams={teams}
            isExpanded={expandedAircraft.has(aircraft.id)}
            onToggleExpand={() => toggleExpand(aircraft.id)}
            onAssign={onAssign}
            onAddOnCall={onAddOnCall}
          />
        ))
      )}
    </div>
  )
}

export default AircraftList
