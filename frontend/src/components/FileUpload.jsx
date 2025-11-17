import { useState, useRef } from 'react'

function FileUpload({ onUpload, loading }) {
  const fileInputRef = useRef(null)
  const [dragActive, setDragActive] = useState(false)

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0])
    }
  }

  const handleChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0])
    }
  }

  const handleFile = (file) => {
    // File size validation (50MB limit)
    const MAX_FILE_SIZE = 50 * 1024 * 1024 // 50MB
    if (file.size > MAX_FILE_SIZE) {
      alert('File too large. Maximum file size is 50MB.')
      return
    }

    // File extension validation
    const validExtensions = ['.xlsx', '.xls', '.csv']
    const fileName = file.name.toLowerCase()
    const fileExtension = fileName.substring(fileName.lastIndexOf('.'))

    if (!validExtensions.includes(fileExtension)) {
      alert('Invalid file type. Please upload .xlsx, .xls, or .csv files only.')
      return
    }

    // MIME type validation (as additional check)
    const validMimeTypes = [
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      'application/vnd.ms-excel',
      'text/csv',
      'application/csv'
    ]

    if (file.type && !validMimeTypes.includes(file.type)) {
      alert('Invalid file type. Please upload Excel or CSV files only.')
      return
    }

    onUpload(file)
  }

  return (
    <div className="card bg-base-100 shadow">
      <div className="card-body">
        <h3 className="card-title mb-4">Upload Excel File</h3>

        <div
          className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition ${
            dragActive ? 'border-primary bg-primary bg-opacity-10' : 'border-base-300'
          } ${loading ? 'opacity-50 pointer-events-none' : ''}`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
          onClick={() => !loading && fileInputRef.current?.click()}
        >
          <input
            ref={fileInputRef}
            type="file"
            className="hidden"
            accept=".xlsx,.xls,.csv"
            onChange={handleChange}
            disabled={loading}
          />

          <div className="space-y-2">
            <div className="text-4xl">📁</div>
            <h4 className="text-lg font-semibold">Drop Excel file here</h4>
            <p className="text-sm opacity-60">or click to select</p>
            <p className="text-xs opacity-50">Supported: .xlsx, .xls, .csv (max 50MB)</p>
          </div>
        </div>

        {loading && (
          <div className="mt-4 flex items-center gap-2">
            <span className="loading loading-spinner loading-md"></span>
            <span className="text-sm opacity-75">Processing file...</span>
          </div>
        )}
      </div>
    </div>
  )
}

export default FileUpload
