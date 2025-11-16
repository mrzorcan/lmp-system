import { useState } from 'react'

function PersonnelModal({ onClose, onSubmit }) {
  const [formData, setFormData] = useState({
    staffId: '',
    name: '',
    role: 'Technician', // Technician, CS, CQM, QMCI, QMMEC
    shift: 'A',
    subShift: 'A1',
    typeRatings: [],
    authorizations: [],
    status: 'Present'
  })

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: value
    }))
  }

  const handleTypeRatingToggle = (rating) => {
    const newRatings = formData.typeRatings.includes(rating)
      ? formData.typeRatings.filter(r => r !== rating)
      : [...formData.typeRatings, rating]
    setFormData(prev => ({
      ...prev,
      typeRatings: newRatings
    }))
  }

  const handleAuthorizationToggle = (auth) => {
    const newAuths = formData.authorizations.includes(auth)
      ? formData.authorizations.filter(a => a !== auth)
      : [...formData.authorizations, auth]
    setFormData(prev => ({
      ...prev,
      authorizations: newAuths
    }))
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!formData.staffId || !formData.name) {
      alert('Please fill in required fields')
      return
    }
    onSubmit(formData)
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="modal-box w-full max-w-2xl max-h-96 overflow-auto">
        <h3 className="font-bold text-lg mb-4">Add New Personnel</h3>

        <form onSubmit={handleSubmit} className="space-y-4">
          {/* Staff ID & Name */}
          <div className="grid grid-cols-2 gap-4">
            <div className="form-control">
              <label className="label">
                <span className="label-text font-semibold">Staff ID *</span>
              </label>
              <input
                type="text"
                name="staffId"
                className="input input-bordered input-sm"
                value={formData.staffId}
                onChange={handleChange}
                placeholder="e.g., T001"
                required
              />
            </div>
            <div className="form-control">
              <label className="label">
                <span className="label-text font-semibold">Name *</span>
              </label>
              <input
                type="text"
                name="name"
                className="input input-bordered input-sm"
                value={formData.name}
                onChange={handleChange}
                placeholder="Full name"
                required
              />
            </div>
          </div>

          {/* Role */}
          <div className="form-control">
            <label className="label">
              <span className="label-text font-semibold">Role</span>
            </label>
            <select
              name="role"
              className="select select-bordered select-sm"
              value={formData.role}
              onChange={handleChange}
            >
              <option>Technician</option>
              <option>CS</option>
              <option>CQM</option>
              <option>QMCI</option>
              <option>QMMEC</option>
            </select>
          </div>

          {/* Shift & Sub-Shift */}
          <div className="grid grid-cols-2 gap-4">
            <div className="form-control">
              <label className="label">
                <span className="label-text font-semibold">Shift</span>
              </label>
              <select
                name="shift"
                className="select select-bordered select-sm"
                value={formData.shift}
                onChange={handleChange}
              >
                <option value="A">A</option>
                <option value="B">B</option>
                <option value="C">C</option>
                <option value="D">D</option>
              </select>
            </div>
            <div className="form-control">
              <label className="label">
                <span className="label-text font-semibold">Sub-Shift</span>
              </label>
              <select
                name="subShift"
                className="select select-bordered select-sm"
                value={formData.subShift}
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
          </div>

          {/* Type Ratings */}
          <div className="form-control">
            <label className="label">
              <span className="label-text font-semibold">Type Ratings</span>
            </label>
            <div className="flex flex-wrap gap-2 mt-2">
              {['A320', 'A320neo', 'B737NG', 'B737MAX'].map(rating => (
                <label key={rating} className="label cursor-pointer">
                  <input
                    type="checkbox"
                    className="checkbox checkbox-sm"
                    checked={formData.typeRatings.includes(rating)}
                    onChange={() => handleTypeRatingToggle(rating)}
                  />
                  <span className="label-text ml-2 text-sm">{rating}</span>
                </label>
              ))}
            </div>
          </div>

          {/* Authorizations */}
          <div className="form-control">
            <label className="label">
              <span className="label-text font-semibold">Authorizations</span>
            </label>
            <div className="flex flex-wrap gap-2 mt-2">
              {['CS', 'CQM', 'QMCI', 'QMMEC'].map(auth => (
                <label key={auth} className="label cursor-pointer">
                  <input
                    type="checkbox"
                    className="checkbox checkbox-sm"
                    checked={formData.authorizations.includes(auth)}
                    onChange={() => handleAuthorizationToggle(auth)}
                  />
                  <span className="label-text ml-2 text-sm">{auth}</span>
                </label>
              ))}
            </div>
          </div>

          {/* Status */}
          <div className="form-control">
            <label className="label">
              <span className="label-text font-semibold">Status</span>
            </label>
            <select
              name="status"
              className="select select-bordered select-sm"
              value={formData.status}
              onChange={handleChange}
            >
              <option>Present</option>
              <option>Late</option>
              <option>Absent</option>
              <option>On Break</option>
              <option>Excused</option>
              <option>Standby</option>
              <option>On-Call Available</option>
            </select>
          </div>

          {/* Actions */}
          <div className="modal-action gap-2">
            <button type="button" className="btn btn-ghost btn-sm" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="btn btn-primary btn-sm">
              Add Personnel
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default PersonnelModal
