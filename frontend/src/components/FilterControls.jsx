import { useState } from 'react'

function FilterControls({ filters, onFilterChange }) {
  const [expanded, setExpanded] = useState(false)

  const handleChange = (key, value) => {
    const newFilters = { ...filters, [key]: value }
    onFilterChange(newFilters)
  }

  const handleTimeRangeChange = (type, value) => {
    const newFilters = {
      ...filters,
      timeRange: { ...filters.timeRange, [type]: value }
    }
    onFilterChange(newFilters)
  }

  return (
    <div className="card bg-base-100 shadow">
      <div className="card-body">
        <div className="flex items-center justify-between mb-4">
          <h3 className="card-title text-lg">Filters & Sorting</h3>
          <button
            className="btn btn-sm btn-ghost"
            onClick={() => setExpanded(!expanded)}
          >
            {expanded ? '▼' : '▶'} Options
          </button>
        </div>

        {expanded && (
          <div className="filter-controls">
            {/* Planning Station */}
            <div className="form-control w-full max-w-xs">
              <label className="label">
                <span className="label-text">Planning Station</span>
              </label>
              <input
                type="text"
                placeholder="Station name"
                className="input input-bordered input-sm w-full"
                value={filters.station}
                onChange={(e) => handleChange('station', e.target.value)}
              />
            </div>

            {/* Unit */}
            <div className="form-control w-full max-w-xs">
              <label className="label">
                <span className="label-text">Unit</span>
              </label>
              <select
                className="select select-bordered select-sm w-full"
                value={filters.unit}
                onChange={(e) => handleChange('unit', e.target.value)}
              >
                <option value="">All Units</option>
                <option value="operation">Operation</option>
                <option value="maintenance">Maintenance</option>
              </select>
            </div>

            {/* Shift */}
            <div className="form-control w-full max-w-xs">
              <label className="label">
                <span className="label-text">Shift</span>
              </label>
              <select
                className="select select-bordered select-sm w-full"
                value={filters.shift}
                onChange={(e) => handleChange('shift', e.target.value)}
              >
                <option value="">All Shifts</option>
                <option value="A">A</option>
                <option value="B">B</option>
                <option value="C">C</option>
                <option value="D">D</option>
              </select>
            </div>

            {/* Sub-Shift */}
            <div className="form-control w-full max-w-xs">
              <label className="label">
                <span className="label-text">Sub-Shift</span>
              </label>
              <select
                className="select select-bordered select-sm w-full"
                value={filters.subShift}
                onChange={(e) => handleChange('subShift', e.target.value)}
              >
                <option value="">All Sub-Shifts</option>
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

            {/* Date */}
            <div className="form-control w-full max-w-xs">
              <label className="label">
                <span className="label-text">Date</span>
              </label>
              <input
                type="date"
                className="input input-bordered input-sm w-full"
                value={filters.date}
                onChange={(e) => handleChange('date', e.target.value)}
              />
            </div>

            {/* Time Range */}
            <div className="form-control w-full max-w-xs">
              <label className="label">
                <span className="label-text">Start Time</span>
              </label>
              <input
                type="time"
                className="input input-bordered input-sm w-full"
                value={filters.timeRange.start}
                onChange={(e) => handleTimeRangeChange('start', e.target.value)}
              />
            </div>

            <div className="form-control w-full max-w-xs">
              <label className="label">
                <span className="label-text">End Time</span>
              </label>
              <input
                type="time"
                className="input input-bordered input-sm w-full"
                value={filters.timeRange.end}
                onChange={(e) => handleTimeRangeChange('end', e.target.value)}
              />
            </div>

            {/* Sort By */}
            <div className="form-control w-full max-w-xs">
              <label className="label">
                <span className="label-text">Sort By</span>
              </label>
              <select
                className="select select-bordered select-sm w-full"
                value={filters.sortBy}
                onChange={(e) => handleChange('sortBy', e.target.value)}
              >
                <option value="ac">Aircraft Tail</option>
                <option value="schedule_start">Schedule Start</option>
                <option value="priority">Priority</option>
                <option value="remaining_daily">Remaining to Daily</option>
              </select>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default FilterControls
