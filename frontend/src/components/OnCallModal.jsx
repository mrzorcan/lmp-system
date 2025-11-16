import { useState } from 'react'

function OnCallModal({ aircraft, onClose, onSubmit }) {
  const [formData, setFormData] = useState({
    faultTitle: '',
    description: '',
    ata: '',
    severity: 'routine', // routine, critical, nogo
    estimatedDuration: 30,
    reference: '',
    notes: ''
  })

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: name === 'estimatedDuration' ? parseInt(value) : value
    }))
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!formData.faultTitle || !formData.description) {
      alert('Please fill in required fields')
      return
    }
    onSubmit(formData)
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="modal-box w-full max-w-2xl max-h-96 overflow-auto">
        <h3 className="font-bold text-lg mb-4">Create On-Call Task</h3>

        <div className="text-sm opacity-75 mb-4 badge badge-info">
          Aircraft: {aircraft.tail}
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          {/* Fault Title */}
          <div className="form-control">
            <label className="label">
              <span className="label-text font-semibold">Fault Title *</span>
            </label>
            <input
              type="text"
              name="faultTitle"
              placeholder="e.g., Engine overheat warning"
              className="input input-bordered"
              value={formData.faultTitle}
              onChange={handleChange}
              required
            />
          </div>

          {/* Description */}
          <div className="form-control">
            <label className="label">
              <span className="label-text font-semibold">Description *</span>
            </label>
            <textarea
              name="description"
              placeholder="Detailed description of the issue"
              className="textarea textarea-bordered h-20"
              value={formData.description}
              onChange={handleChange}
              required
            />
          </div>

          {/* ATA */}
          <div className="form-control">
            <label className="label">
              <span className="label-text">ATA Code</span>
            </label>
            <input
              type="text"
              name="ata"
              placeholder="e.g., 70"
              className="input input-bordered"
              value={formData.ata}
              onChange={handleChange}
            />
          </div>

          {/* Severity */}
          <div className="form-control">
            <label className="label">
              <span className="label-text font-semibold">Severity *</span>
            </label>
            <select
              name="severity"
              className="select select-bordered"
              value={formData.severity}
              onChange={handleChange}
            >
              <option value="routine">Routine</option>
              <option value="critical">Critical</option>
              <option value="nogo">No-Go</option>
            </select>
          </div>

          {/* Estimated Duration */}
          <div className="form-control">
            <label className="label">
              <span className="label-text">Estimated Duration (minutes)</span>
            </label>
            <input
              type="number"
              name="estimatedDuration"
              className="input input-bordered"
              value={formData.estimatedDuration}
              onChange={handleChange}
              min="1"
            />
          </div>

          {/* Reference */}
          <div className="form-control">
            <label className="label">
              <span className="label-text">Reference</span>
            </label>
            <input
              type="text"
              name="reference"
              placeholder="e.g., Pilot report, Maintenance log"
              className="input input-bordered"
              value={formData.reference}
              onChange={handleChange}
            />
          </div>

          {/* Notes */}
          <div className="form-control">
            <label className="label">
              <span className="label-text">Notes</span>
            </label>
            <textarea
              name="notes"
              placeholder="Additional notes"
              className="textarea textarea-bordered h-16"
              value={formData.notes}
              onChange={handleChange}
            />
          </div>

          {/* Actions */}
          <div className="modal-action gap-2">
            <button type="button" className="btn btn-ghost" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="btn btn-primary">
              Create On-Call Task
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default OnCallModal
