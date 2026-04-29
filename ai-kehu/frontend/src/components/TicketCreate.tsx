import { useState } from 'react'
import { ArrowLeft, Send, Loader2 } from 'lucide-react'

interface TicketCreateProps {
  onSuccess: (ticketId: string) => void
  onCancel: () => void
}

export default function TicketCreate({ onSuccess, onCancel }: TicketCreateProps) {
  const [formData, setFormData] = useState({
    customer_id: '',
    customer_email: '',
    customer_name: '',
    subject: '',
    content: '',
  })
  const [submitting, setSubmitting] = useState(false)
  const [result, setResult] = useState<any>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setSubmitting(true)

    try {
      const response = await fetch('/api/tickets', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData),
      })
      const data = await response.json()
      setResult(data)
      onSuccess(data.ticket.id)
    } catch (error) {
      console.error('创建工单失败:', error)
      alert('创建工单失败')
    } finally {
      setSubmitting(false)
    }
  }

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    setFormData(prev => ({
      ...prev,
      [e.target.name]: e.target.value,
    }))
  }

  const fillDemoData = () => {
    const demos = [
      {
        customer_id: 'ENT-001',
        customer_email: 'admin@enterprise.com',
        customer_name: '张经理',
        subject: '支付网关ERROR_5023错误 - 紧急',
        content: '我们的支付网关显示ERROR_5023错误，客户无法完成付款。这是关键业务问题，请立即处理！影响所有企业客户。',
      },
      {
        customer_id: 'STD-001',
        customer_email: 'user@example.com',
        customer_name: '李用户',
        subject: '忘记密码无法登录',
        content: '我忘记了我的账户密码，尝试重置但没有收到邮件。请帮助我恢复访问权限。',
      },
      {
        customer_id: 'BUS-001',
        customer_email: 'finance@company.com',
        customer_name: '王财务',
        subject: '发票申请',
        content: '我需要申请上个月服务费的增值税专用发票，金额$5,000。请协助处理。',
      },
    ]
    const random = demos[Math.floor(Math.random() * demos.length)]
    setFormData(random)
  }

  return (
    <div className="max-w-3xl mx-auto">
      {/* 头部 */}
      <div className="flex items-center gap-4 mb-6">
        <button
          onClick={onCancel}
          className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
        >
          <ArrowLeft className="w-5 h-5 text-gray-600" />
        </button>
        <h2 className="text-2xl font-bold text-gray-900">创建新工单</h2>
        <button
          onClick={fillDemoData}
          className="ml-auto px-3 py-1.5 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors text-sm"
        >
          填充示例数据
        </button>
      </div>

      <form onSubmit={handleSubmit} className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 space-y-6">
        {/* 客户信息 */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              客户ID <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              name="customer_id"
              value={formData.customer_id}
              onChange={handleChange}
              required
              placeholder="如: ENT-001"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
            <p className="text-xs text-gray-500 mt-1">ENT开头=企业, BUS=商业, STD=标准</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              客户邮箱 <span className="text-red-500">*</span>
            </label>
            <input
              type="email"
              name="customer_email"
              value={formData.customer_email}
              onChange={handleChange}
              required
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              客户姓名 <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              name="customer_name"
              value={formData.customer_name}
              onChange={handleChange}
              required
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>
        </div>

        {/* 工单主题 */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            主题 <span className="text-red-500">*</span>
          </label>
          <input
            type="text"
            name="subject"
            value={formData.subject}
            onChange={handleChange}
            required
            placeholder="简要描述问题"
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
        </div>

        {/* 工单内容 */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            详细描述 <span className="text-red-500">*</span>
          </label>
          <textarea
            name="content"
            value={formData.content}
            onChange={handleChange}
            required
            rows={6}
            placeholder="请详细描述您遇到的问题，包括错误代码、操作步骤等"
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
          />
        </div>

        {/* 提交按钮 */}
        <div className="flex justify-end gap-3">
          <button
            type="button"
            onClick={onCancel}
            className="px-6 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
          >
            取消
          </button>
          <button
            type="submit"
            disabled={submitting}
            className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center gap-2 disabled:opacity-50"
          >
            {submitting ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                处理中...
              </>
            ) : (
              <>
                <Send className="w-4 h-4" />
                提交工单
              </>
            )}
          </button>
        </div>
      </form>

      {/* 提示信息 */}
      <div className="mt-6 bg-blue-50 rounded-lg p-4 text-sm text-blue-700">
        <h4 className="font-semibold mb-2">系统将自动执行以下处理:</h4>
        <ol className="list-decimal list-inside space-y-1">
          <li>ParserAgent - 提取客户等级、金额、错误代码、情绪词</li>
          <li>ClassifierAgent - 执行长链推理，跨上下文关联分类</li>
          <li>PriorityEvaluatorAgent - 评估情绪强度、财务影响、故障风险</li>
          <li>AutoResponderAgent - 尝试自动生成回复</li>
          <li>RouterAgent - 执行加权投票，路由到合适团队</li>
        </ol>
      </div>
    </div>
  )
}
