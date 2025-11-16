import { useState } from 'react'
import PersonnelModal from './PersonnelModal'

function PersonnelList({ personnel, onAdd }) {
  const [showModal, setShowModal] = useState(false)
  const [searchTerm, setSearchTerm] = useState('')

  const filteredPersonnel = personnel.filter(p =>
    p.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    p.id?.toLowerCase().includes(searchTerm.toLowerCase()) ||
    p.registerId?.toLowerCase().includes(searchTerm.toLowerCase())
  )

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex justify-between items-center">
        <h3 className="text-xl font-bold">Personnel Database</h3>
        <button
          className="btn btn-primary"
          onClick={() => setShowModal(true)}
        >
          + Add Personnel
        </button>
      </div>

      {/* Search */}
      <div className="form-control">
        <input
          type="text"
          placeholder="Search by name or staff ID..."
          className="input input-bordered"
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />
      </div>

      {/* Personnel Table */}
      <div className="overflow-x-auto">
        <table className="table table-zebra w-full">
          <thead className="bg-base-300">
            <tr>
              <th>Staff ID</th>
              <th>Name</th>
              <th>Role</th>
              <th>Shift</th>
              <th>Type Ratings</th>
              <th>Status</th>
              <th>Workload</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {filteredPersonnel.length === 0 ? (
              <tr>
                <td colSpan="8" className="text-center py-8 opacity-50">
                  No personnel found
                </td>
              </tr>
            ) : (
              filteredPersonnel.map(person => (
                <tr key={person.id || person.registerId}>
                  <td><span className="font-mono text-sm">{person.id || person.registerId}</span></td>
                  <td>{person.name}</td>
                  <td>{person.role}</td>
                  <td>
                    <span className="badge badge-primary">{person.shift}{person.subShift ? `-${person.subShift}` : ''}</span>
                  </td>
                  <td className="text-xs">
                    {person.typeRatings?.map(tr => (
                      <span key={tr} className="badge badge-sm badge-info mr-1">
                        {tr}
                      </span>
                    ))}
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
                  <td>
                    <div className="w-20">
                      <progress
                        className="progress"
                        value={person.workload}
                        max="100"
                      ></progress>
                      <span className="text-xs">{person.workload}%</span>
                    </div>
                  </td>
                  <td>
                    <button className="btn btn-ghost btn-xs">Edit</button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Modal */}
      {showModal && (
        <PersonnelModal
          onClose={() => setShowModal(false)}
          onSubmit={(data) => {
            onAdd(data)
            setShowModal(false)
          }}
        />
      )}
    </div>
  )
}

export default PersonnelList
