function TeamSelector({ job, aircraft, teams = [], isAircraftAssignment = false, onClose, onSelect }) {
  // Evaluate team eligibility based on job/aircraft requirements
  const evaluateTeamEligibility = (team) => {
    let eligibility = 'green'

    console.log('Evaluating team:', team.teamName, {
      teamTypeRatings: team.typeRatings,
      aircraftType: aircraft.acType,
      hasTypeRating: team.typeRatings?.includes(aircraft.acType)
    })

    // Check if team has workload capacity (less than 80%)
    if (team.workload && team.workload > 80) {
      eligibility = 'yellow'
    }

    // Check if team has required type ratings for aircraft
    // Only mark as red if team has ratings defined but doesn't include this type
    if (team.typeRatings && team.typeRatings.length > 0) {
      if (!team.typeRatings.includes(aircraft.acType)) {
        console.log('Type rating check: team has ratings but not for this aircraft - marking yellow')
        eligibility = 'yellow'  // Changed from 'red' to 'yellow'
      }
    }

    // For aircraft-level assignment, check if any job has NO-GO restriction
    if (isAircraftAssignment) {
      const hasNoGoJob = aircraft.jobs?.some(j => j.restriction === 'NO_GO')
      if (hasNoGoJob && team.authorizations && !team.authorizations.includes('CS')) {
        eligibility = 'red'
      }
    } else {
      // For job-level assignment
      if (job?.restriction === 'NO_GO' && team.authorizations && !team.authorizations.includes('CS')) {
        eligibility = 'red'
      }
    }

    console.log('Final eligibility:', eligibility)
    return eligibility
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="modal-box w-full max-w-2xl max-h-96 overflow-auto">
        <h3 className="font-bold text-lg mb-4">
          {isAircraftAssignment ? 'Assign Team to Aircraft' : 'Select Team for Task'}
        </h3>

        <div className="text-sm opacity-75 mb-4">
          <div>Aircraft: <span className="font-semibold">{aircraft.tail}</span> ({aircraft.acType})</div>
          {isAircraftAssignment ? (
            <div>Jobs: <span className="font-semibold">{aircraft.jobs?.length || 0} tasks</span></div>
          ) : (
            <>
              <div>Task: <span className="font-semibold">{job?.description}</span></div>
              {job?.restriction && (
                <div className="text-warning">
                  {job.restriction === 'NO_GO' && '🚫 Requires NO-GO Authorization'}
                  {job.restriction === 'CRITICAL_LIMITS' && '⚠️ Critical Limits Task'}
                </div>
              )}
            </>
          )}
        </div>

        <div className="space-y-2">
          {teams && teams.length > 0 ? (
            teams.map(team => {
              const eligibility = evaluateTeamEligibility(team)
              console.log('Team:', team.teamName, 'Eligibility:', eligibility, 'Team data:', team)
              return (
                <div
                  key={team.id}
                  className={`border rounded p-3 transition ${
                    eligibility === 'red'
                      ? 'border-error bg-error bg-opacity-10 cursor-not-allowed opacity-50'
                      : 'border-base-300 hover:bg-base-200 cursor-pointer'
                  }`}
                  onClick={() => {
                    console.log('Clicked team:', team.id, 'Eligibility:', eligibility)
                    if (eligibility !== 'red') {
                      onSelect(team.id)
                    }
                  }}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex-grow">
                      <div className="font-semibold flex items-center gap-2">
                        {team.teamName || `Team ${team.id}`}
                        <span className={`badge ${
                          eligibility === 'green' ? 'badge-success' :
                          eligibility === 'yellow' ? 'badge-warning' :
                          'badge-error'
                        }`}>
                          {eligibility === 'green' && '✓'}
                          {eligibility === 'yellow' && '~'}
                          {eligibility === 'red' && '✗'}
                        </span>
                      </div>
                      <div className="text-xs opacity-70">
                        Leader: {team.leader}
                      </div>
                      <div className="text-xs opacity-70">
                        Members: {team.totalMembers || team.members?.length || 0}
                      </div>
                      <div className="text-xs opacity-70">
                        Shift: {team.shift}{team.subShift ? `-${team.subShift}` : ''}
                      </div>
                      <div className="text-xs opacity-70">
                        Type Ratings: {team.typeRatings?.join(', ') || 'N/A'}
                      </div>
                    </div>
                    <div className="text-right">
                      <div className="badge badge-info">Workload: {team.workload || 0}%</div>
                    </div>
                  </div>
                </div>
              )
            })
          ) : (
            <div className="text-center text-sm opacity-50 py-4">
              No teams available. Please import shift data first.
            </div>
          )}
        </div>

        <div className="modal-action mt-6">
          <button className="btn btn-ghost" onClick={onClose}>
            Cancel
          </button>
        </div>
      </div>
    </div>
  )
}

export default TeamSelector
