import { useState, useEffect } from 'react'
import PersonnelList from '../components/PersonnelList'
import TeamBuilder from '../components/TeamBuilder'
import AttendanceTracker from '../components/AttendanceTracker'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api'

function ShiftManagementModule() {
  const [personnel, setPersonnel] = useState([])
  const [allPersonnel, setAllPersonnel] = useState([]) // For attendance tracking
  const [teams, setTeams] = useState([])
  const [activeTab, setActiveTab] = useState('personnel') // personnel, teams, attendance
  const [loading, setLoading] = useState(false)

  // Auto-load personnel and teams on component mount
  useEffect(() => {
    let isMounted = true

    const loadData = async () => {
      try {
        // Load present personnel only (for team building)
        const personnelResponse = await fetch(`${API_BASE_URL}/shift/personnel`)
        if (!personnelResponse.ok) throw new Error('Failed to fetch personnel')
        const personnelData = await personnelResponse.json()

        // Load all personnel (for attendance tracking)
        const allPersonnelResponse = await fetch(`${API_BASE_URL}/shift/personnel?all=true`)
        if (!allPersonnelResponse.ok) throw new Error('Failed to fetch all personnel')
        const allPersonnelData = await allPersonnelResponse.json()

        // Load teams
        const teamsResponse = await fetch(`${API_BASE_URL}/shift/teams`)
        if (!teamsResponse.ok) throw new Error('Failed to fetch teams')
        const teamsData = await teamsResponse.json()

        if (isMounted) {
          setPersonnel(personnelData.personnel || [])
          setAllPersonnel(allPersonnelData.personnel || [])
          setTeams(teamsData.teams || [])
          console.log('Loaded personnel:', personnelData.total)
          console.log('Loaded teams:', teamsData.total)
        }
      } catch (error) {
        if (isMounted) {
          console.error('Failed to load data:', error)
        }
      }
    }
    loadData()

    return () => {
      isMounted = false
    }
  }, [])

  const handlePersonnelAdd = async (personnelData) => {
    try {
      const response = await fetch(`${API_BASE_URL}/shift/personnel`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(personnelData)
      })
      if (!response.ok) throw new Error(`HTTP ${response.status}`)
      const data = await response.json()
      setPersonnel(data.personnel || [])
    } catch (error) {
      console.error('Failed to add personnel:', error)
      alert('Failed to add personnel: ' + error.message)
    }
  }

  const handleTeamCreate = async (teamData) => {
    try {
      const response = await fetch(`${API_BASE_URL}/shift/teams`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(teamData)
      })
      if (!response.ok) throw new Error(`HTTP ${response.status}`)
      const data = await response.json()
      setTeams(data.teams || [])
    } catch (error) {
      console.error('Failed to create team:', error)
      alert('Failed to create team: ' + error.message)
    }
  }

  const handleTeamDelete = async (teamId) => {
    if (!confirm('Are you sure you want to delete this team?')) {
      return
    }
    
    try {
      const response = await fetch(`${API_BASE_URL}/shift/teams/${teamId}`, {
        method: 'DELETE'
      })
      if (!response.ok) throw new Error(`HTTP ${response.status}`)
      const data = await response.json()
      setTeams(data.teams || [])
      alert('Team deleted successfully')
    } catch (error) {
      console.error('Failed to delete team:', error)
      alert('Failed to delete team: ' + error.message)
    }
  }

  const handleAttendanceUpdate = async (attendanceData) => {
    try {
      const response = await fetch(`${API_BASE_URL}/shift/attendance`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(attendanceData)
      })
      if (!response.ok) throw new Error(`HTTP ${response.status}`)
      const data = await response.json()
      
      // Update both personnel lists
      setAllPersonnel(data.personnel || [])
      
      // Filter present personnel
      const presentPersonnel = (data.personnel || []).filter(p => p.status === 'Present')
      setPersonnel(presentPersonnel)
      
      // Reload teams to reflect attendance changes
      const teamsResponse = await fetch(`${API_BASE_URL}/shift/teams`)
      if (teamsResponse.ok) {
        const teamsData = await teamsResponse.json()
        setTeams(teamsData.teams || [])
      }
    } catch (error) {
      console.error('Failed to update attendance:', error)
      alert('Failed to update attendance: ' + error.message)
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="card bg-base-200 shadow">
        <div className="card-body">
          <h2 className="card-title text-2xl mb-4">Shift Management</h2>
          <p className="text-sm opacity-75">
            Manage personnel, build teams, and track attendance
          </p>
          {personnel.length > 0 && (
            <div className="alert alert-success mt-4">
              <div>
                <span>✅ Auto-loaded: {personnel.length} personnel, {teams.length} teams</span>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Tabs */}
      <div className="tabs tabs-bordered w-full">
        <button
          className={`tab ${activeTab === 'personnel' ? 'tab-active' : ''}`}
          onClick={() => setActiveTab('personnel')}
        >
          Personnel
        </button>
        <button
          className={`tab ${activeTab === 'teams' ? 'tab-active' : ''}`}
          onClick={() => setActiveTab('teams')}
        >
          Teams
        </button>
        <button
          className={`tab ${activeTab === 'attendance' ? 'tab-active' : ''}`}
          onClick={() => setActiveTab('attendance')}
        >
          Attendance
        </button>
      </div>

      {/* Content */}
      {activeTab === 'personnel' && (
        <PersonnelList
          personnel={personnel}
          onAdd={handlePersonnelAdd}
        />
      )}

      {activeTab === 'teams' && (
        <TeamBuilder
          personnel={personnel}
          teams={teams}
          onCreate={handleTeamCreate}
          onDelete={handleTeamDelete}
        />
      )}

      {activeTab === 'attendance' && (
        <AttendanceTracker
          personnel={allPersonnel}
          onUpdate={handleAttendanceUpdate}
        />
      )}
    </div>
  )
}

export default ShiftManagementModule
