import { useState } from 'react'
import TeamSelector from './TeamSelector'

function JobRow({ job, aircraft, isOnCall = false, teams = [], onAssign }) {
  const [showTeamSelector, setShowTeamSelector] = useState(false)

  return (
    <div className={`job-row ${isOnCall ? 'oncall' : ''}`}>
      <div className="flex items-start gap-4">
        <div className="flex-grow">
          {/* Job Type Badge */}
          <div className="mb-2 flex items-center gap-2">
            {isOnCall && <span className="badge badge-error">ON-CALL</span>}
            <span className="badge">{job.itemType}</span>

            {/* Critical Markings */}
            {job.restriction === 'NO_GO' && (
              <span className="critical-badge">🚫 NO GO</span>
            )}
            {job.restriction === 'CRITICAL_LIMITS' && (
              <span className="warning-badge">⚠️ CRITICAL</span>
            )}
          </div>

          {/* Job Details */}
          <div className="space-y-1 text-sm">
            <div className="font-semibold">{job.description}</div>
            <div className="opacity-75 text-xs">
              ATA: <span className="font-mono">{job.ata}</span>
            </div>

            {/* Schedule Info */}
            <div className="flex gap-4 text-xs opacity-70">
              <span>📅 Start: {job.scheduleStart}</span>
              <span>📅 End: {job.scheduleEnd}</span>
              <span>⏱️ {job.estimatedDuration}m</span>
            </div>
          </div>
        </div>

        {/* Assignment Section */}
        <div className="flex-shrink-0">
          {job.assignedTeam ? (
            <div className="p-2 bg-success bg-opacity-20 rounded text-success text-sm font-semibold">
              ✓ {job.assignedTeam.leader}
            </div>
          ) : (
            <button
              className="btn btn-primary btn-sm"
              onClick={() => setShowTeamSelector(true)}
            >
              Assign Team
            </button>
          )}
        </div>
      </div>

      {/* Team Selector Modal */}
      {showTeamSelector && (
        <TeamSelector
          job={job}
          aircraft={aircraft}
          teams={teams}
          isAircraftAssignment={false}
          onClose={() => setShowTeamSelector(false)}
          onSelect={(teamId) => {
            onAssign(aircraft.id, job.id, teamId)
            setShowTeamSelector(false)
          }}
        />
      )}
    </div>
  )
}

export default JobRow
