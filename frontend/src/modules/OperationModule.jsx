import { useState, useEffect } from 'react'
import FilterControls from '../components/FilterControls'
import AircraftList from '../components/AircraftList'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api'

function OperationModule() {
  const [aircrafts, setAircrafts] = useState([])
  const [teams, setTeams] = useState([])
  const [filters, setFilters] = useState({
    station: '',
    unit: '', // Operation / Maintenance
    shift: '',
    subShift: '',
    date: '',
    timeRange: { start: '', end: '' },
    sortBy: 'ac' // ac, schedule_start, priority, remaining_daily
  })
  const [loading, setLoading] = useState(false)
  const [dataLoaded, setDataLoaded] = useState(false)

  // Fetch teams from shift module on component mount
  useEffect(() => {
    let isMounted = true

    const fetchTeams = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/shift/personnel`)
        if (!response.ok) throw new Error('Failed to fetch personnel')
        const data = await response.json()

        // Fetch teams data
        const teamsResponse = await fetch(`${API_BASE_URL}/shift/teams`)
        if (!teamsResponse.ok) throw new Error('Failed to fetch teams')
        const teamsData = await teamsResponse.json()

        if (isMounted) {
          setTeams(teamsData.teams || [])
        }
      } catch (error) {
        if (isMounted) {
          console.error('Failed to fetch teams:', error)
        }
      }
    }
    fetchTeams()

    return () => {
      isMounted = false
    }
  }, [])

  // Auto-load aircraft data on component mount
  useEffect(() => {
    let isMounted = true

    const loadAircraftData = async () => {
      if (dataLoaded) return

      if (isMounted) setLoading(true)
      try {
        const response = await fetch(`${API_BASE_URL}/operation/aircrafts`)
        if (!response.ok) throw new Error('Failed to fetch aircrafts')
        const data = await response.json()

        if (isMounted) {
          setAircrafts(data.aircrafts || [])
          setDataLoaded(true)
          if (data.sourceFile) {
            console.log('Loaded data from:', data.sourceFile)
          }
        }
      } catch (error) {
        if (isMounted) {
          console.error('Failed to load aircraft data:', error)
        }
      } finally {
        if (isMounted) setLoading(false)
      }
    }
    loadAircraftData()

    return () => {
      isMounted = false
    }
  }, [dataLoaded])

  const handleFilterChange = (newFilters) => {
    setFilters(newFilters)
  }

  const handleAssignTask = async (aircraftId, taskId, teamId) => {
    try {
      const response = await fetch(`${API_BASE_URL}/operation/assign`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ aircraftId, taskId, teamId })
      })
      if (!response.ok) throw new Error(`HTTP ${response.status}`)
      const data = await response.json()
      // Update local state
      setAircrafts(data.aircrafts || [])

      // Show conflict warning if conflicts detected
      if (data.conflicts && data.conflicts.length > 0) {
        const conflictDetails = data.conflicts
          .map(c => `• ${c.description} (${c.scheduleStart} - ${c.scheduleEnd})`)
          .join('\n')
        alert(`⚠️ Schedule Conflicts Detected!\n\nThis job overlaps with:\n${conflictDetails}\n\nPlease review schedule or reassign.`)
      } else {
        alert('✓ Task assigned successfully')
      }
    } catch (error) {
      console.error('Assignment failed:', error)
      alert('Assignment failed: ' + error.message)
    }
  }

  const handleAddOnCall = async (aircraftId, onCallData) => {
    try {
      const response = await fetch(`${API_BASE_URL}/operation/oncall`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ aircraftId, ...onCallData })
      })
      if (!response.ok) throw new Error(`HTTP ${response.status}`)
      const data = await response.json()
      setAircrafts(data.aircrafts || [])
    } catch (error) {
      console.error('On-Call task creation failed:', error)
      alert('On-Call task creation failed: ' + error.message)
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="card bg-base-200 shadow">
        <div className="card-body">
          <h2 className="card-title text-2xl mb-4">Operation Module</h2>
          <p className="text-sm opacity-75">
            Manage aircraft daily maintenance, scheduled tasks, and on-call requests
          </p>
          {loading && (
            <div className="text-sm text-info mt-2">Loading aircraft data...</div>
          )}
        </div>
      </div>

      {/* Filters */}
      {aircrafts && aircrafts.length > 0 && (
        <FilterControls
          filters={filters}
          onFilterChange={handleFilterChange}
        />
      )}

      {/* Aircraft List */}
      {aircrafts && aircrafts.length > 0 ? (
        <AircraftList
          aircrafts={aircrafts}
          teams={teams}
          filters={filters}
          onAssign={handleAssignTask}
          onAddOnCall={handleAddOnCall}
        />
      ) : (
        <div className="card bg-base-200 shadow">
          <div className="card-body text-center">
            <h3 className="text-lg opacity-50">
              {loading ? 'Loading data...' : 'No aircraft data available'}
            </h3>
            <p className="opacity-40">
              {loading ? 'Please wait...' : 'Place Excel files in backend/uploads folder'}
            </p>
          </div>
        </div>
      )}
    </div>
  )
}

export default OperationModule
