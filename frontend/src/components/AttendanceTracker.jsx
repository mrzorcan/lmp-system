import { useState } from 'react'

function AttendanceTracker({ personnel, onUpdate }) {
  const [selectedDate, setSelectedDate] = useState(
    new Date().toISOString().split('T')[0]
  )

  const handleStatusChange = (personnelId, status) => {
    onUpdate({
      personnelId,
      date: selectedDate,
      status,
      absentReason: status === 'Absent' ? '' : null
    })
  }

  return (
    <div className="space-y-6">
      {/* Date Selector */}
      <div className="form-control max-w-xs">
        <label className="label">
          <span className="label-text font-bold">Select Date</span>
        </label>
        <input
          type="date"
          className="input input-bordered"
          value={selectedDate}
          onChange={(e) => setSelectedDate(e.target.value)}
        />
      </div>

      {/* Attendance Table */}
      <div className="overflow-x-auto">
        <table className="table table-zebra w-full">
          <thead className="bg-base-300">
            <tr>
              <th>Name</th>
              <th>Staff ID</th>
              <th>Role</th>
              <th>Shift</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {personnel.map(person => (
              <tr key={person.id}>
                <td>{person.name}</td>
                <td><span className="font-mono text-sm">{person.staffId}</span></td>
                <td>{person.role}</td>
                <td>
                  <span className="badge">{person.shift}</span>
                </td>
                <td>
                  <span className={`badge ${
                    person.status === 'Present' ? 'badge-success' :
                    person.status === 'Absent' ? 'badge-error' :
                    'badge-warning'
                  }`}>
                    {person.status}
                  </span>
                </td>
                <td className="space-x-2">
                  <select
                    className="select select-bordered select-sm max-w-xs"
                    value={person.status}
                    onChange={(e) => handleStatusChange(person.id, e.target.value)}
                  >
                    <option value="Present">Present</option>
                    <option value="Late">Late</option>
                    <option value="Absent">Absent</option>
                    <option value="On Break">On Break</option>
                    <option value="Excused">Excused</option>
                    <option value="Standby">Standby</option>
                    <option value="On-Call Available">On-Call Available</option>
                  </select>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-4 gap-4">
        <div className="stat bg-success bg-opacity-20 rounded">
          <div className="stat-title text-success">Present</div>
          <div className="stat-value text-success">
            {personnel.filter(p => p.status === 'Present').length}
          </div>
        </div>
        <div className="stat bg-error bg-opacity-20 rounded">
          <div className="stat-title text-error">Absent</div>
          <div className="stat-value text-error">
            {personnel.filter(p => p.status === 'Absent').length}
          </div>
        </div>
        <div className="stat bg-warning bg-opacity-20 rounded">
          <div className="stat-title text-warning">Late</div>
          <div className="stat-value text-warning">
            {personnel.filter(p => p.status === 'Late').length}
          </div>
        </div>
        <div className="stat bg-info bg-opacity-20 rounded">
          <div className="stat-title text-info">Standby</div>
          <div className="stat-value text-info">
            {personnel.filter(p => p.status === 'Standby').length}
          </div>
        </div>
      </div>
    </div>
  )
}

export default AttendanceTracker
