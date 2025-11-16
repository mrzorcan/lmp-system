import { useState } from 'react'
import JobRow from './JobRow'
import OnCallModal from './OnCallModal'
import TeamSelector from './TeamSelector'

function AircraftCard({ aircraft, teams, isExpanded, onToggleExpand, onAssign, onAddOnCall }) {
  const [showOnCallModal, setShowOnCallModal] = useState(false)
  const [showTeamSelector, setShowTeamSelector] = useState(false)

  // Critical markings
  const hasCritical = aircraft.jobs?.some(j => j.restriction === 'CRITICAL_LIMITS')
  const hasNoGo = aircraft.jobs?.some(j => j.restriction === 'NO_GO')

  // Check if aircraft has assigned team (check first job with assignment)
  const aircraftTeam = aircraft.jobs?.find(j => j.assignedTeam)?.assignedTeam

  // Handle unassign - remove team from all jobs
  const handleUnassign = (e) => {
    e.stopPropagation()
    if (window.confirm('Remove team assignment from all jobs on this aircraft?')) {
      // For each job with assignment, call onAssign with null to remove
      aircraft.jobs?.forEach(job => {
        if (job.assignedTeam) {
          onAssign(aircraft.id, job.id, null)
        }
      })
    }
  }

  // Get overall schedule range for all jobs
  const getScheduleRange = () => {
    if (!aircraft.jobs || aircraft.jobs.length === 0) {
      return { start: 'N/A', end: 'N/A' }
    }

    const validJobs = aircraft.jobs.filter(j => j.scheduleStart && j.scheduleEnd)
    if (validJobs.length === 0) {
      return { start: 'N/A', end: 'N/A' }
    }

    // Sort jobs by schedule start time
    const sorted = [...validJobs].sort((a, b) => {
      return new Date(a.scheduleStart) - new Date(b.scheduleStart)
    })

    return {
      start: sorted[0]?.scheduleStart || 'N/A',
      end: sorted[sorted.length - 1]?.scheduleEnd || 'N/A'
    }
  }

  const scheduleRange = getScheduleRange()

  return (
    <div className="card bg-base-100 shadow-md border border-base-300">
      {/* Aircraft Header */}
      <div className="aircraft-header flex items-center justify-between gap-4">
        <div
          className="flex-grow cursor-pointer flex items-center gap-4"
          onClick={onToggleExpand}
        >
          <div>
            <div className="flex items-center gap-2">
              <span className="text-4xl font-bold">{aircraft.tail}</span>
              {hasNoGo && <span className="text-3xl" title="NO GO">🚫</span>}
              {hasCritical && <span className="text-3xl" title="CRITICAL">⚠️</span>}
            </div>
            <div className="text-sm opacity-75 font-semibold">{aircraft.acType}</div>
          </div>

          <div className="flex gap-6 text-base items-center">
            {aircraft.remainingToDaily && aircraft.remainingToDaily < 100 && (
              <div className="badge badge-warning text-base py-3">
                R.D.: {aircraft.remainingToDaily}h
              </div>
            )}
            
            {/* Flight Information */}
            {aircraft.flightInfo && (
              <div className="flex gap-4 items-center bg-blue-50 px-3 py-1 rounded-lg border border-blue-200">
                <div className="font-bold text-blue-700">
                  ✈️ {aircraft.flightInfo.flightNumber}
                </div>
                <div className="text-sm font-semibold text-blue-600">
                  {aircraft.flightInfo.from} → {aircraft.flightInfo.to}
                </div>
                {aircraft.flightInfo.stand && (
                  <div className="badge badge-primary text-xs">
                    Stand: {aircraft.flightInfo.stand}
                  </div>
                )}
                {aircraft.flightInfo.state && (
                  <div className="badge badge-ghost text-xs">
                    {aircraft.flightInfo.state}
                  </div>
                )}
              </div>
            )}
            
            <div className="font-semibold">📅 {aircraft.leta || scheduleRange.start}</div>
            <div className="font-semibold">🔚 {aircraft.letd || scheduleRange.end}</div>
            {aircraft.groundTime && (
              <div className="badge badge-success text-base py-3">
                ⏱️ {aircraft.groundTime}
              </div>
            )}
            <div className="badge badge-info text-base py-3">📍 {aircraft.parkPosition}</div>
            {aircraft.slotConflict && (
              <div className="badge badge-error text-base py-3">⚠️ CONFLICT</div>
            )}
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex gap-2">
          <button
            className="btn btn-warning btn-sm"
            onClick={(e) => {
              e.stopPropagation()
              setShowOnCallModal(true)
            }}
            title="Add On-Call Task"
          >
            + On-Call
          </button>
          {aircraftTeam ? (
            <div className="flex items-center gap-2 bg-success bg-opacity-20 px-3 py-2 rounded">
              <span className="text-success font-semibold">✓ {aircraftTeam.leader}</span>
              <button
                className="btn btn-error btn-xs"
                onClick={handleUnassign}
                title="Unassign team"
              >
                ✕
              </button>
            </div>
          ) : (
            <button
              className="btn btn-primary btn-sm"
              onClick={(e) => {
                e.stopPropagation()
                setShowTeamSelector(true)
              }}
            >
              Assign Team
            </button>
          )}
          <button
            className="btn btn-ghost btn-sm"
            onClick={(e) => {
              e.stopPropagation()
              onToggleExpand()
            }}
          >
            {isExpanded ? '▼' : '▶'}
          </button>
        </div>
      </div>

      {/* Expanded Content */}
      {isExpanded && (
        <div className="card-body bg-base-50">
          {/* Flight Information Details */}
          {aircraft.flightInfo && (
            <div className="mb-4 p-4 bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg border-2 border-blue-200">
              <h4 className="font-bold text-lg mb-3 text-blue-800">🛫 Flight Information</h4>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div>
                  <div className="text-xs opacity-70 uppercase">Flight Number</div>
                  <div className="font-bold text-lg text-blue-700">{aircraft.flightInfo.flightNumber}</div>
                </div>
                <div>
                  <div className="text-xs opacity-70 uppercase">Route</div>
                  <div className="font-bold text-lg">{aircraft.flightInfo.from} → {aircraft.flightInfo.to}</div>
                </div>
                <div>
                  <div className="text-xs opacity-70 uppercase">Stand</div>
                  <div className="font-bold text-lg">{aircraft.flightInfo.stand || 'N/A'}</div>
                </div>
                <div>
                  <div className="text-xs opacity-70 uppercase">State</div>
                  <div className="font-bold text-lg">{aircraft.flightInfo.state || 'N/A'}</div>
                </div>
                <div>
                  <div className="text-xs opacity-70 uppercase">ETA (Arrival)</div>
                  <div className="font-semibold">{aircraft.flightInfo.eta || aircraft.leta}</div>
                </div>
                <div>
                  <div className="text-xs opacity-70 uppercase">ETD (Departure)</div>
                  <div className="font-semibold">{aircraft.flightInfo.etd || aircraft.letd}</div>
                </div>
                <div>
                  <div className="text-xs opacity-70 uppercase">Ground Time</div>
                  <div className="font-bold text-green-700">{aircraft.groundTime || 'N/A'}</div>
                </div>
                {aircraft.flightInfo.previousFlight && (
                  <div>
                    <div className="text-xs opacity-70 uppercase">Previous Flight</div>
                    <div className="font-semibold text-sm">{aircraft.flightInfo.previousFlight}</div>
                  </div>
                )}
              </div>
            </div>
          )}
          
          {/* Daily Jobs */}
          {aircraft.dailyJobs && aircraft.dailyJobs.length > 0 && (
            <div className="space-y-2">
              <h4 className="section-header">Daily Jobs</h4>
              {aircraft.dailyJobs.map(job => (
                <JobRow
                  key={job.id}
                  job={job}
                  aircraft={aircraft}
                  teams={teams}
                  onAssign={onAssign}
                />
              ))}
            </div>
          )}

          {/* On-Call Requests */}
          {aircraft.onCallJobs && aircraft.onCallJobs.length > 0 && (
            <div className="space-y-2">
              <h4 className="section-header bg-red-200 text-red-900">On-Call Requests</h4>
              {aircraft.onCallJobs.map(job => (
                <JobRow
                  key={job.id}
                  job={job}
                  aircraft={aircraft}
                  teams={teams}
                  onAssign={onAssign}
                  isOnCall={true}
                />
              ))}
              <button
                className="btn btn-sm btn-outline btn-error w-full"
                onClick={() => setShowOnCallModal(true)}
              >
                + Add On-Call Task
              </button>
            </div>
          )}

          {/* Scheduled Maintenance */}
          {aircraft.scheduledJobs && aircraft.scheduledJobs.length > 0 && (
            <div className="space-y-2">
              <h4 className="section-header">Scheduled Maintenance</h4>
              {aircraft.scheduledJobs.map(job => (
                <JobRow
                  key={job.id}
                  job={job}
                  aircraft={aircraft}
                  teams={teams}
                  onAssign={onAssign}
                />
              ))}
            </div>
          )}

          {/* Add On-Call Button (if no on-call section) */}
          {(!aircraft.onCallJobs || aircraft.onCallJobs.length === 0) && (
            <button
              className="btn btn-outline btn-error btn-sm w-full"
              onClick={() => setShowOnCallModal(true)}
            >
              + Create On-Call Task
            </button>
          )}
        </div>
      )}

      {/* On-Call Modal */}
      {showOnCallModal && (
        <OnCallModal
          aircraft={aircraft}
          onClose={() => setShowOnCallModal(false)}
          onSubmit={(data) => {
            onAddOnCall(aircraft.id, data)
            setShowOnCallModal(false)
          }}
        />
      )}

      {/* Team Selector Modal - Aircraft Level */}
      {showTeamSelector && (
        <TeamSelector
          job={null}
          aircraft={aircraft}
          teams={teams}
          isAircraftAssignment={true}
          onClose={() => setShowTeamSelector(false)}
          onSelect={(teamId) => {
            // Assign all jobs in the aircraft to the selected team
            aircraft.jobs?.forEach(job => {
              onAssign(aircraft.id, job.id, teamId)
            })
            setShowTeamSelector(false)
          }}
        />
      )}
    </div>
  )
}

export default AircraftCard
