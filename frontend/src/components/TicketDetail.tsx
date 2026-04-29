import { useEffect, useState } from 'react'
import { ArrowLeft, Clock, User, Mail, Tag, AlertCircle, CheckCircle, Bot } from 'lucide-react'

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
  auto_reply: string | null
  entities: {
    customer_tier: string | null
    amount: number | null
    error_code: string | null
    emotion_keywords: string[]
    urgency_keywords: string[]
    product_mentions: string[]
  } | null
  agent_decisions: Array<{
    agent_name: string
    decision: string
    confidence: number
    reasoning: string
    timestamp: string
  }>
}

interface TicketDetailProps {
  ticketId: string | null
  onBack: () => void
}

const statusConfig: Record<string, { color: string; icon: React.ReactNode; label: string }> = {
  pending: { color: 'bg-yellow-100 text-yellow-800', icon: <Clock className="w-4 h-4" />, label: '待处理' },
  processing: { color: 'bg-blue-100 text-blue-800', icon: <Clock className="w-4 h-4" />, label: '处理中' },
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

export default function TicketDetail({ ticketId, onBack }: TicketDetailProps) {
  const [ticket, setTicket] = useState<Ticket | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (ticketId) {
      fetchTicket()
    }
  }, [ticketId])

  const fetchTicket = async () => {
    try {
      const response = await fetch(`/api/tickets/${ticketId}`)
      const data = await response.json()
      setTicket(data)
    } catch (error) {
      console.error('获取工单详情失败:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  if (!ticket) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500">工单不存在</p>
        <button
          onClick={onBack}
          className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
        >
          返回列表
        </button>
      </div>
    )
  }

  const status = statusConfig[ticket.status] || statusConfig.pending
  const priority = ticket.priority ? priorityConfig[ticket.priority] : null

  return (
    <div className="max-w-4xl mx-auto">
      {/* 头部 */}
      <div className="flex items-center gap-4 mb-6">
        <button
          onClick={onBack}
          className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
        >
          <ArrowLeft className="w-5 h-5 text-gray-600" />
        </button>
        <div>
          <h2 className="text-2xl font-bold text-gray-900">{ticket.id}</h2>
          <p className="text-sm text-gray-500">创建于 {new Date(ticket.timestamp).toLocaleString()}</p>
        </div>
        <div className="ml-auto flex items-center gap-2">
          <span className={`inline-flex items-center gap-1 px-3 py-1.5 rounded-full text-sm font-medium ${status.color}`}>
            {status.icon}
            {status.label}
          </span>
          {priority && (
            <span className={`inline-flex items-center px-3 py-1.5 rounded-full text-sm font-medium ${priority.color}`}>
              {priority.label}
            </span>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* 左侧：工单内容 */}
        <div className="lg:col-span-2 space-y-6">
          {/* 基本信息卡片 */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <Tag className="w-5 h-5 text-blue-600" />
              工单信息
            </h3>
            <div className="space-y-4">
              <div>
                <label className="text-sm font-medium text-gray-500">主题</label>
                <p className="text-gray-900 font-medium mt-1">{ticket.subject}</p>
              </div>
              <div>
                <label className="text-sm font-medium text-gray-500">详细描述</label>
                <p className="text-gray-700 mt-1 whitespace-pre-wrap">{ticket.content}</p>
              </div>
            </div>
          </div>

          {/* 提取的实体信息 */}
          {ticket.entities && (
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <Bot className="w-5 h-5 text-purple-600" />
                AI提取的实体信息
              </h3>
              <div className="grid grid-cols-2 gap-4">
                <div className="p-3 bg-gray-50 rounded-lg">
                  <label className="text-xs font-medium text-gray-500">客户等级</label>
                  <p className="text-gray-900 font-medium">
                    {ticket.entities.customer_tier || '-'}
                  </p>
                </div>
                <div className="p-3 bg-gray-50 rounded-lg">
                  <label className="text-xs font-medium text-gray-500">涉及金额</label>
                  <p className="text-gray-900 font-medium">
                    {ticket.entities.amount ? `$${ticket.entities.amount}` : '-'}
                  </p>
                </div>
                <div className="p-3 bg-gray-50 rounded-lg">
                  <label className="text-xs font-medium text-gray-500">错误代码</label>
                  <p className="text-gray-900 font-medium">
                    {ticket.entities.error_code || '-'}
                  </p>
                </div>
                <div className="p-3 bg-gray-50 rounded-lg">
                  <label className="text-xs font-medium text-gray-500">产品提及</label>
                  <p className="text-gray-900 font-medium">
                    {ticket.entities.product_mentions?.join(', ') || '-'}
                  </p>
                </div>
              </div>
              {ticket.entities.emotion_keywords.length > 0 && (
                <div className="mt-4">
                  <label className="text-xs font-medium text-gray-500">情绪关键词</label>
                  <div className="flex flex-wrap gap-2 mt-1">
                    {ticket.entities.emotion_keywords.map((kw, idx) => (
                      <span key={idx} className="px-2 py-1 bg-red-100 text-red-700 rounded text-xs">
                        {kw}
                      </span>
                    ))}
                  </div>
                </div>
              )}
              {ticket.entities.urgency_keywords.length > 0 && (
                <div className="mt-4">
                  <label className="text-xs font-medium text-gray-500">紧急关键词</label>
                  <div className="flex flex-wrap gap-2 mt-1">
                    {ticket.entities.urgency_keywords.map((kw, idx) => (
                      <span key={idx} className="px-2 py-1 bg-orange-100 text-orange-700 rounded text-xs">
                        {kw}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Agent决策过程 */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <Bot className="w-5 h-5 text-green-600" />
              Agent决策过程
            </h3>
            <div className="space-y-4">
              {ticket.agent_decisions.map((decision, idx) => (
                <div key={idx} className="border-l-4 border-blue-500 pl-4 py-2">
                  <div className="flex items-center justify-between">
                    <h4 className="font-medium text-gray-900">{decision.agent_name}</h4>
                    <span className="text-xs text-gray-500">
                      置信度: {decision.confidence.toFixed(2)}
                    </span>
                  </div>
                  <p className="text-sm text-blue-600 font-medium mt-1">{decision.decision}</p>
                  <pre className="text-xs text-gray-500 mt-2 whitespace-pre-wrap bg-gray-50 p-2 rounded">
                    {decision.reasoning}
                  </pre>
                </div>
              ))}
            </div>
          </div>

          {/* 自动回复内容 */}
          {ticket.auto_reply && (
            <div className="bg-green-50 rounded-xl border border-green-200 p-6">
              <h3 className="text-lg font-semibold text-green-900 mb-4 flex items-center gap-2">
                <CheckCircle className="w-5 h-5" />
                自动生成的回复
              </h3>
              <pre className="text-sm text-green-800 whitespace-pre-wrap">{ticket.auto_reply}</pre>
            </div>
          )}
        </div>

        {/* 右侧：客户和分配信息 */}
        <div className="space-y-6">
          {/* 客户信息 */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <User className="w-5 h-5 text-blue-600" />
              客户信息
            </h3>
            <div className="space-y-3">
              <div>
                <label className="text-xs font-medium text-gray-500">客户姓名</label>
                <p className="text-gray-900">{ticket.customer_name}</p>
              </div>
              <div>
                <label className="text-xs font-medium text-gray-500">客户ID</label>
                <p className="text-gray-900">{ticket.customer_id}</p>
              </div>
              <div>
                <label className="text-xs font-medium text-gray-500">邮箱</label>
                <p className="text-gray-900 flex items-center gap-1">
                  <Mail className="w-4 h-4" />
                  {ticket.customer_email}
                </p>
              </div>
            </div>
          </div>

          {/* 分配信息 */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <AlertCircle className="w-5 h-5 text-orange-600" />
              分配信息
            </h3>
            <div className="space-y-3">
              <div>
                <label className="text-xs font-medium text-gray-500">分配团队</label>
                <p className="text-gray-900 font-medium">{ticket.assigned_team || '待分配'}</p>
              </div>
              <div>
                <label className="text-xs font-medium text-gray-500">负责Agent</label>
                <p className="text-gray-900">{ticket.assigned_agent || '待分配'}</p>
              </div>
              <div>
                <label className="text-xs font-medium text-gray-500">优先级分数</label>
                <div className="flex items-center gap-2">
                  <div className="flex-1 bg-gray-200 rounded-full h-2">
                    <div
                      className="bg-blue-600 h-2 rounded-full transition-all"
                      style={{ width: `${ticket.priority_score || 0}%` }}
                    ></div>
                  </div>
                  <span className="text-sm font-medium">{ticket.priority_score || 0}/100</span>
                </div>
              </div>
            </div>
          </div>

          {/* 分类信息 */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <Tag className="w-5 h-5 text-purple-600" />
              分类信息
            </h3>
            <div className="space-y-3">
              <div>
                <label className="text-xs font-medium text-gray-500">工单类别</label>
                <p className="text-gray-900 font-medium">
                  {ticket.category ? categoryLabels[ticket.category] || ticket.category : '未分类'}
                </p>
              </div>
              <div>
                <label className="text-xs font-medium text-gray-500">优先级</label>
                <p className="text-gray-900">{ticket.priority || '未评估'}</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
