import { AppProvider, useApp } from './contexts/AppContext'
import { Sidebar } from './components/Sidebar'
import { ChatArea } from './components/ChatArea'
import { ProviderSelector } from './components/ProviderSelector'

function AppLayout() {
  const { currentSessionId } = useApp()

  return (
    <div className="flex h-screen bg-gray-900">
      {/* Sidebar */}
      <Sidebar />

      {/* Main Area */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <header className="h-14 bg-gray-800 border-b border-gray-700 flex items-center justify-between px-4">
          <h2 className="text-white font-medium">
            {currentSessionId ? 'Chat' : 'AI Chat Agent'}
          </h2>
          <ProviderSelector />
        </header>

        {/* Chat */}
        <ChatArea sessionId={currentSessionId} />
      </div>
    </div>
  )
}

function App() {
  return (
    <AppProvider>
      <AppLayout />
    </AppProvider>
  )
}

export default App
