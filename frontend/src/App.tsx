import { AuthProvider, useAuth } from './contexts/AuthContext'
import { AppProvider, useApp } from './contexts/AppContext'
import { Sidebar } from './components/Sidebar'
import { ChatArea } from './components/ChatArea'
import { DocumentsPage } from './pages/DocumentsPage'
import { ProviderSelector } from './components/ProviderSelector'
import { LoginPage } from './pages/LoginPage'
import { useState } from 'react'
import { Bars3Icon, XMarkIcon, ArrowRightOnRectangleIcon } from '@heroicons/react/24/outline'

function AppLayout() {
  const { currentSessionId, currentView } = useApp()
  const { user, logout } = useAuth()
  const [sidebarOpen, setSidebarOpen] = useState(false)

  return (
    <div className="flex h-screen bg-gray-900 overflow-hidden">
      {/* Mobile sidebar overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-40 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar - responsive */}
      <div className={`
        fixed inset-y-0 left-0 z-50 lg:relative lg:z-0
        transform transition-transform duration-300 ease-in-out
        ${sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}
      `}>
        <Sidebar />
      </div>

      {/* Main Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Header - responsive */}
        <header className="h-14 bg-gray-800 border-b border-gray-700 flex items-center justify-between px-4 flex-shrink-0">
          <div className="flex items-center gap-3">
            {/* Mobile menu button */}
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="p-2 rounded-lg hover:bg-gray-700 lg:hidden"
            >
              {sidebarOpen ? (
                <XMarkIcon className="w-6 h-6 text-white" />
              ) : (
                <Bars3Icon className="w-6 h-6 text-white" />
              )}
            </button>

            <h2 className="text-white font-medium truncate">
              {currentView === 'documents' ? 'Documents' : (currentSessionId ? 'Chat' : 'AI Chat Agent')}
            </h2>
          </div>

          <div className="flex items-center gap-4">
            {currentView === 'chat' && <ProviderSelector />}

            {/* User menu */}
            <div className="flex items-center gap-2 text-gray-400">
              <span className="text-sm hidden sm:inline">{user?.email}</span>
              <button
                onClick={logout}
                className="p-2 hover:bg-gray-700 rounded-lg transition-colors"
                title="Logout"
              >
                <ArrowRightOnRectangleIcon className="w-5 h-5" />
              </button>
            </div>
          </div>
        </header>

        {/* Main Content - conditional based on currentView */}
        {currentView === 'documents' ? (
          <DocumentsPage />
        ) : (
          <ChatArea sessionId={currentSessionId} />
        )}
      </div>
    </div>
  )
}

function AuthenticatedApp() {
  const { user, isLoading } = useAuth()

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center">
        <div className="text-white">Loading...</div>
      </div>
    )
  }

  if (!user) {
    return <LoginPage />
  }

  return (
    <AppProvider>
      <AppLayout />
    </AppProvider>
  )
}

function App() {
  return (
    <AuthProvider>
      <AuthenticatedApp />
    </AuthProvider>
  )
}

export default App
