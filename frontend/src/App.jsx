import { useState } from 'react'
import OperationModule from './modules/OperationModule'
import ShiftManagementModule from './modules/ShiftManagementModule'
import './App.css'

function App() {
  const [activeModule, setActiveModule] = useState('operation')
  const [isDarkMode, setIsDarkMode] = useState(false)

  return (
    <div className={isDarkMode ? 'dark' : ''}>
      <div className="min-h-screen bg-base-100">
        {/* Navigation */}
        <nav className="navbar text-white shadow-lg sticky top-0 z-40 px-6" style={{ backgroundColor: 'rgb(99, 108, 114)' }}>
          <div className="flex-1">
            <h1 className="text-2xl font-bold">LMP</h1>
            <p className="text-xs opacity-90">Line Maintenance Planning</p>
          </div>

          <div className="flex-none gap-4">
            <div className="tabs tabs-boxed" style={{ backgroundColor: 'rgb(80, 88, 94)' }}>
              <button
                className={`tab ${activeModule === 'operation' ? 'tab-active' : ''}`}
                onClick={() => setActiveModule('operation')}
              >
                Operation
              </button>
              <button
                className={`tab ${activeModule === 'shift' ? 'tab-active' : ''}`}
                onClick={() => setActiveModule('shift')}
              >
                Shift Management
              </button>
            </div>

            <button
              className="btn btn-circle btn-ghost"
              onClick={() => setIsDarkMode(!isDarkMode)}
              title={isDarkMode ? 'Light Mode' : 'Dark Mode'}
            >
              {isDarkMode ? '☀️' : '🌙'}
            </button>
          </div>
        </nav>

        {/* Main Content */}
        <main className="w-full px-6 py-4">
          {activeModule === 'operation' && <OperationModule />}
          {activeModule === 'shift' && <ShiftManagementModule />}
        </main>

        {/* Footer */}
        <footer className="footer footer-center bg-base-200 text-base-content p-4 mt-8 w-full">
          <div>
            <p>Line Maintenance Planning System v1.0</p>
            <p className="text-xs opacity-75">© 2024 All rights reserved</p>
          </div>
        </footer>
      </div>
    </div>
  )
}

export default App
