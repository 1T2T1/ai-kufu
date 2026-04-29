import { useState } from 'react'
import Dashboard from './components/Dashboard'
import TicketList from './components/TicketList'
import TicketCreate from './components/TicketCreate'
import TicketDetail from './components/TicketDetail'
import AgentFlow from './components/AgentFlow'

export type View = 'dashboard' | 'tickets' | 'create' | 'detail' | 'agents'

function App() {
  const [currentView, setCurrentView] = useState<View>('dashboard')
  const [selectedTicketId, setSelectedTicketId] = useState<string | null>(null)

  const handleViewTicket = (ticketId: string) => {
    setSelectedTicketId(ticketId)
    setCurrentView('detail')
  }

  const renderContent = () => {
    switch (currentView) {
      case 'dashboard':
        return <Dashboard onViewTickets={() => setCurrentView('tickets')} />
      case 'tickets':
        return (
          <TicketList
            onViewTicket={handleViewTicket}
            onCreateTicket={() => setCurrentView('create')}
          />
        )
      case 'create':
        return (
          <TicketCreate
            onSuccess={(ticketId) => handleViewTicket(ticketId)}
            onCancel={() => setCurrentView('tickets')}
          />
        )
      case 'detail':
        return (
          <TicketDetail
            ticketId={selectedTicketId}
            onBack={() => setCurrentView('tickets')}
          />
        )
      case 'agents':
        return <AgentFlow />
      default:
        return <Dashboard onViewTickets={() => setCurrentView('tickets')} />
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                </svg>
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">智能客服工单系统</h1>
                <p className="text-xs text-gray-500">AI驱动的自动分类与路由</p>
              </div>
            </div>
            <nav className="flex space-x-4">
              <button
                onClick={() => setCurrentView('dashboard')}
                className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                  currentView === 'dashboard'
                    ? 'bg-blue-100 text-blue-700'
                    : 'text-gray-600 hover:bg-gray-100'
                }`}
              >
                仪表盘
              </button>
              <button
                onClick={() => setCurrentView('tickets')}
                className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                  currentView === 'tickets' || currentView === 'detail'
                    ? 'bg-blue-100 text-blue-700'
                    : 'text-gray-600 hover:bg-gray-100'
                }`}
              >
                工单列表
              </button>
              <button
                onClick={() => setCurrentView('agents')}
                className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                  currentView === 'agents'
                    ? 'bg-blue-100 text-blue-700'
                    : 'text-gray-600 hover:bg-gray-100'
                }`}
              >
                Agent流程
              </button>
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {renderContent()}
      </main>
    </div>
  )
}

export default App
