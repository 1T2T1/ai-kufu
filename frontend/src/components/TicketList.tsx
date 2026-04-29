import { useEffect, useState } from 'react'
import { Plus, Eye, Clock, AlertCircle, CheckCircle, Loader2 } from 'lucide-react'

interface Ticket {
  id: string
  customer_id: string
  customer_email: string
  customer_name: string
  subject: string
  content: string
  timestamp: string
  status: string
  category: string | null
  priority: string | null
  priority_score: number | null
  assigned_team: string | null
  assigned_agent: string | null
}

interface TicketListProps {
  onViewTicket: (ticketId: string) => void
  onCreateTicket: () => void
}

const statusConfig: Record<string, { color: string; icon: React.ReactNode; label: string }> = {
  pending: { color: 'bg-yellow-100 text-yellow-800', icon: <Clock className="w-4 h-4" />, label: '待处理' },
  processing: { color: 'bg-blue-100 text-blue-800', icon: <Loader2 className="w-4 h-4" />, label: '处理中' },
  auto_resolved: { color: 'bg-green-100 text-green-800', icon: <CheckCircle className="w-4 h-4" />, label: '自动解决' },
  escalated: { color: 'bg-red-100 text-red-800', icon: <AlertCircle className="w-4 h-4" />, label: '已升级' },
  resolved: { color: 'bg-gray-100 text-gray-800', icon: <CheckCircle className="w-4 h-4" />, label: '已解决' },
}

const priorityConfig: Record<string, { color: string; label: string }> = {
  P1: { color: 'bg-red-600 text-white', label: 'P1-紧急' },
  P2: { color: 'bg-orange-500 text-white', label: 'P2-高' },
  P3: { color: 'bg-blue-500 text-white', label: 'P3-中' },
  P4: { color: 'bg-gray-400 text-white', label: 'P4-低' },
}

const categoryLabels: Record<string, string> = {
  password_reset: '密码重置',
  billing_query: '账单查询',
  technical_issue: '技术问题',
  feature_request: '功能建议',
  complaint: '投诉',
  sales_inquiry: '销售咨询',
  refund_request: '退款请求',
  other: '其他',
}

export default function TicketList({ onViewTicket, onCreateTicket }: TicketListProps) {
  const [tickets, setTickets] = useState<Ticket[]>([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState<string>('all')

  useEffect(() => {
    fetchTickets()
    const interval = setInterval(fetchTickets, 10000)
    return () => clearInterval(interval)
  }, [])

  const fetchTickets = async () => {
    try {
      const response = await fetch('/api/tickets')
      const data = await response.json()
      setTickets(data)
    } catch (error) {
      console.error('获取工单列表失败:', error)
    } finally {
      setLoading(false)
    }
  }

  const filteredTickets = tickets.filter(ticket => {
    if (filter === 'all') return true
    if (filter === 'auto') return ticket.status === 'auto_resolved'
    if (filter === 'escalated') return ticket.status === 'escalated'
    if (filter === 'p1') return ticket.priority === 'P1'
    return ticket.status === filter
  })

  const generateDemoData = async () => {
    try {
      setLoading(true)
      await fetch('/api/demo/generate?count=10', { method: 'POST' })
      await fetchTickets()
    } catch (error) {
      console.error('生成演示数据失败:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading && tickets.length === 0) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* 头部 */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">工单列表</h2>
          <p className="text-sm text-gray-500 mt-1">共 {tickets.length} 个工单</p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={generateDemoData}
            className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors text-sm"
          >
            生成演示数据
          </button>
          <button
            onClick={onCreateTicket}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center gap-2"
          >
            <Plus className="w-4 h-4" />
            新建工单
          </button>
        </div>
      </div>

      {/* 过滤器 */}
      <div className="flex flex-wrap gap-2">
        {[
          { key: 'all', label: '全部' },
          { key: 'auto', label: '自动解决' },
          { key: 'escalated', label: '已升级' },
          { key: 'p1', label: 'P1紧急' },
        ].map(({ key, label }) => (
          <button
            key={key}
            onClick={() => setFilter(key)}
            className={`px-3 py-1.5 rounded-full text-sm font-medium transition-colors ${
              filter === key
                ? 'bg-blue-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {/* 工单表格 */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">工单号</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">主题</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">客户</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">类别</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">优先级</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">状态</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">分配团队</th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">操作</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {filteredTickets.length === 0 ? (
                <tr>
                  <td colSpan={8} className="px-6 py-12 text-center text-gray-500">
                    暂无符合条件的工单
                  </td>
                </tr>
              ) : (
                filteredTickets.map((ticket) => {
                  const status = statusConfig[ticket.status] || statusConfig.pending
                  const priority = ticket.priority ? priorityConfig[ticket.priority] : null

                  return (
                    <tr key={ticket.id} className="hover:bg-gray-50 transition-colors">
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                        {ticket.id}
                      </td>
                      <td className="px-6 py-4 text-sm text-gray-900 max-w-xs truncate">
                        {ticket.subject}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        <div>{ticket.customer_name}</div>
                        <div className="text-xs text-gray-400">{ticket.customer_id}</div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {ticket.category ? categoryLabels[ticket.category] || ticket.category : '-'}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        {priority ? (
                          <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${priority.color}`}>
                            {priority.label}
                          </span>
                        ) : (
                          <span className="text-gray-400">-</span>
                        )}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium ${status.color}`}>
                          {status.icon}
                          {status.label}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {ticket.assigned_team ? (
                          <div>
                            <div className="text-gray-900">{ticket.assigned_team}</div>
                            <div className="text-xs text-gray-400">{ticket.assigned_agent}</div>
                          </div>
                        ) : (
                          '-'
                        )}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                        <button
                          onClick={() => onViewTicket(ticket.id)}
                          className="text-blue-600 hover:text-blue-900 flex items-center gap-1 ml-auto"
                        >
                          <Eye className="w-4 h-4" />
                          查看
                        </button>
                      </td>
                    </tr>
                  )
                })
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
