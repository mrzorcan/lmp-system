import { useState } from 'react'

function TeamBuilder({ personnel, teams, onCreate, onDelete }) {
  const [showForm, setShowForm] = useState(false)
  const [formData, setFormData] = useState({
    teamName: '',
    leader: '',
    members: [],
    type: 'mixed', // operation, maintenance, mixed
    shift: 'A1'
  })

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: value
    }))
  }

  const handleMemberToggle = (memberId) => {
    const newMembers = formData.members.includes(memberId)
      ? formData.members.filter(m => m !== memberId)
      : [...formData.members, memberId]
    setFormData(prev => ({
      ...prev,
      members: newMembers
    }))
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!formData.leader || formData.members.length === 0) {
      alert('Please select a leader and at least one member')
      return
    }
    onCreate({
      ...formData,
      teamName: formData.teamName || `Team ${new Date().toLocaleString()}`
    })
    setFormData({
      teamName: '',
      leader: '',
      members: [],
      type: 'mixed',
      shift: 'A1'
    })
    setShowForm(false)
  }

  return (
    <div className="space-y-6">
      {/* Create Team Button */}
      <button
        className="btn btn-primary"
        onClick={() => setShowForm(!showForm)}
      >
        {showForm ? '✕ Cancel' : '+ Create Team'}
      </button>

      {/* Team Creation Form */}
      {showForm && (
        <div className="card bg-base-100 shadow">
          <div className="card-body">
            <h3 className="card-title">Create New Team</h3>

            <form onSubmit={handleSubmit} className="space-y-4">
              {/* Team Name */}
              <div className="form-control">
                <label className="label">
                  <span className="label-text">Team Name (Optional)</span>
                </label>
                <input
                  type="text"
                  name="teamName"
                  className="input input-bordered"
                  value={formData.teamName}
                  onChange={handleChange}
                  placeholder="e.g., Team Alpha"
                />
              </div>

              {/* Shift */}
              <div className="form-control">
                <label className="label">
                  <span className="label-text font-semibold">Shift *</span>
                </label>
                <select
                  name="shift"
                  className="select select-bordered"
                  value={formData.shift}
                  onChange={handleChange}
                >
                  <option value="A1">A1</option>
                  <option value="A2">A2</option>
                  <option value="B1">B1</option>
                  <option value="B2">B2</option>
                  <option value="C1">C1</option>
                  <option value="C2">C2</option>
                  <option value="D1">D1</option>
                  <option value="D2">D2</option>
                </select>
              </div>

              {/* Type */}
              <div className="form-control">
                <label className="label">
                  <span className="label-text font-semibold">Team Type</span>
                </label>
                <select
                  name="type"
                  className="select select-bordered"
                  value={formData.type}
                  onChange={handleChange}
                >
                  <option value="operation">Operation</option>
                  <option value="maintenance">Maintenance</option>
                  <option value="mixed">Mixed</option>
                </select>
              </div>

              {/* Leader Selection */}
              <div className="form-control">
                <label className="label">
                  <span className="label-text font-semibold">Team Leader *</span>
                  <span className="label-text-alt text-warning">Must have type ratings</span>
                </label>
                <select
                  name="leader"
                  className="select select-bordered"
                  value={formData.leader}
                  onChange={handleChange}
                >
                  <option value="">Select leader</option>
                  {personnel
                    .filter(person => person.typeRatings && person.typeRatings.length > 0)
                    .map(person => (
                      <option key={person.id} value={person.id}>
                        {person.name} ({person.staffId}) - {person.typeRatings?.join(', ')}
                      </option>
                    ))}
                </select>
                <label className="label">
                  <span className="label-text-alt">
                    {personnel.filter(p => !p.typeRatings || p.typeRatings.length === 0).length} personnel excluded (no type ratings)
                  </span>
                </label>
              </div>

              {/* Members Selection */}
              <div className="form-control">
                <label className="label">
                  <span className="label-text font-semibold">Team Members *</span>
                  <span className="label-text-alt">Leader is automatically excluded</span>
                </label>
                <div className="space-y-2 max-h-40 overflow-y-auto border border-base-300 rounded p-2">
                  {personnel
                    .filter(person => person.id !== formData.leader) // Exclude selected leader
                    .map(person => (
                      <label key={person.id} className="label cursor-pointer">
                        <input
                          type="checkbox"
                          className="checkbox"
                          checked={formData.members.includes(person.id)}
                          onChange={() => handleMemberToggle(person.id)}
                        />
                        <span className="label-text flex-grow">
                          {person.name} ({person.staffId})
                        </span>
                        {person.typeRatings && person.typeRatings.length > 0 && (
                          <span className="badge badge-sm badge-info">
                            {person.typeRatings.join(', ')}
                          </span>
                        )}
                      </label>
                    ))}
                </div>
                {formData.leader && (
                  <label className="label">
                    <span className="label-text-alt text-info">
                      ℹ️ {personnel.find(p => p.id === formData.leader)?.name} is excluded as leader
                    </span>
                  </label>
                )}
              </div>

              {/* Summary */}
              <div className="alert alert-info">
                <div>
                  <h4 className="font-bold">Team Summary</h4>
                  <p className="text-sm">
                    Leader: {formData.leader ? personnel.find(p => p.id === formData.leader)?.name : 'Not selected'}
                  </p>
                  <p className="text-sm">
                    Members: {formData.members.length} selected
                  </p>
                </div>
              </div>

              {/* Actions */}
              <div className="flex gap-2">
                <button
                  type="button"
                  className="btn btn-ghost flex-1"
                  onClick={() => setShowForm(false)}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn btn-primary flex-1"
                >
                  Create Team
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Teams List */}
      <div className="space-y-4">
        <h3 className="text-xl font-bold">Teams ({teams.length})</h3>
        {teams.length === 0 ? (
          <div className="card bg-base-200">
            <div className="card-body text-center">
              <p className="opacity-50">No teams created yet</p>
            </div>
          </div>
        ) : (
          teams.map(team => (
            <div key={team.id} className="card bg-base-100 shadow">
              <div className="card-body">
                <div className="flex justify-between items-start">
                  <h4 className="card-title">{team.teamName}</h4>
                  {onDelete && (
                    <button
                      className="btn btn-sm btn-error btn-outline"
                      onClick={() => onDelete(team.id)}
                      title="Delete Team"
                    >
                      🗑️ Delete
                    </button>
                  )}
                </div>
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <strong>Leader:</strong> {team.leader}
                  </div>
                  <div>
                    <strong>Shift:</strong> <span className="badge">{team.shift}</span>
                  </div>
                  <div>
                    <strong>Type:</strong> <span className="badge badge-info">{team.type}</span>
                  </div>
                  <div>
                    <strong>Members:</strong> {team.members?.length || 0}
                  </div>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}

export default TeamBuilder
