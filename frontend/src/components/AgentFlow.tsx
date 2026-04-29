import { useState } from 'react'
import { ArrowRight, Bot, FileSearch, Tags, MessageSquare, AlertTriangle, GitMerge, CheckCircle } from 'lucide-react'

interface AgentStep {
  id: number
  name: string
  icon: React.ReactNode
  title: string
  description: string
  details: string[]
  color: string
}

const agentSteps: AgentStep[] = [
  {
    id: 1,
    name: 'ParserAgent',
    icon: <FileSearch className="w-6 h-6" />,
    title: 'Agent 1: 解析器',
    description: '提取非结构化文本中的关键实体',
    details: [
      '• 客户等级识别 (Enterprise/Business/Premium/Standard)',
      '• 金额提取 (账单/退款相关)',
      '• 错误代码识别 (ERROR_####, #数字格式)',
      '• 情绪关键词分析 (urgent/angry/worried/satisfied)',
      '• 紧急程度评估 (system down/outage等)',
      '• 产品提及识别 (API/支付网关/Webhook等)'
    ],
    color: 'bg-blue-500'
  },
  {
    id: 2,
    name: 'ClassifierAgent',
    icon: <Tags className="w-6 h-6" />,
    title: 'Agent 2: 分类器',
    description: '执行长链推理，跨上下文关联判断',
    details: [
      '• 步骤1: 初始模式匹配 (关键词评分)',
      '• 步骤2: 上下文分析 (支付失败/批量影响检测)',
      '• 步骤3: 实体关联推理 (客户等级+情绪+金额)',
      '• 步骤4: 历史工单关联 (问题复发/批量投诉检测)',
      '• 步骤5: 最终决策 (综合评分+置信度计算)',
      '• 输出: 工单类别 (8种标准分类)'
    ],
    color: 'bg-green-500'
  },
  {
    id: 3,
    name: 'PriorityEvaluatorAgent',
    icon: <AlertTriangle className="w-6 h-6" />,
    title: 'Agent 4: 优先级评估器',
    description: '多维度评估输出0-100紧急分数',
    details: [
      '• 维度1: 情绪强度评分 (0-25分)',
      '   - 紧急关键词权重 (urgent/asap/critical)',
      '   - 情绪词分析 (angry/worried/satisfied)',
      '   - 内容长度因子 (长篇投诉加权)',
      '• 维度2: 财务影响评分 (0-30分)',
      '   - 金额等级评估 (>$10K最高权重)',
      '   - 退款请求识别 (+8分)',
      '   - 支付失败检测 (+10分)',
      '• 维度3: 故障扩散风险 (0-25分)',
      '   - 系统宕机关键词 (+15分)',
      '   - 批量影响检测 (+10分)',
      '   - 错误代码存在 (+5分)',
      '   - 支付网关关联 (+8分)',
      '• 维度4: 客户价值评分 (0-20分)',
      '   - Enterprise客户 (20分)',
      '   - Business客户 (15分)',
      '• 总分映射: 80+=P1, 60+=P2, 35+=P3, <35=P4'
    ],
    color: 'bg-orange-500'
  },
  {
    id: 4,
    name: 'AutoResponderAgent',
    icon: <MessageSquare className="w-6 h-6" />,
    title: 'Agent 3: 自动回复器',
    description: '处理标准问题，自动生成回复',
    details: [
      '• 自动解决判定条件:',
      '   - 类别为 password_reset / billing_query',
      '   - 优先级非 P1/P2',
      '   - 情绪非 angry/furious/outraged',
      '• 知识库模板匹配:',
      '   - 密码重置模板 (forgot/reset关键词)',
      '   - 发票申请模板 (invoice关键词)',
      '   - 退款模板 (refund关键词)',
      '• 模板变量填充:',
      '   - {customer_email}, {reset_link}',
      '   - {amount}, {invoice_type}',
      '   - 门户链接自动生成',
      '• 输出: 个性化自动回复 / 转人工标记'
    ],
    color: 'bg-purple-500'
  },
  {
    id: 5,
    name: 'RouterAgent',
    icon: <GitMerge className="w-6 h-6" />,
    title: 'Agent 5: 路由仲裁者',
    description: '多Agent冲突时执行加权投票',
    details: [
      '• 冲突检测:',
      '   - 优先级分歧检测 (Parser vs Classifier)',
      '   - 处理方式分歧 (自动回复 vs 人工处理)',
      '• 加权投票机制:',
      '   - 类别匹配权重 (0.4)',
      '   - 优先级适配权重 (0.3 * P1/P2/P3/P4系数)',
      '   - 负载均衡扣分 (高负载团队-0.2)',
      '   - 企业客户加权 (+0.2 CS, +0.15 Tech)',
      '   - Agent置信度加成 (Parser>0.8 +0.1)',
      '• 团队分配策略:',
      '   - technical_support: 技术问题/功能建议',
      '   - billing_support: 账单/退款',
      '   - customer_success: 投诉/销售咨询',
      '   - general_support: 密码重置/其他',
      '• 负载均衡: 轮询选择负载最低的Agent'
    ],
    color: 'bg-red-500'
  }
]

export default function AgentFlow() {
  const [selectedStep, setSelectedStep] = useState<AgentStep>(agentSteps[0])

  return (
    <div className="space-y-6">
      <div className="text-center mb-8">
        <h2 className="text-3xl font-bold text-gray-900 mb-2">多Agent协作流程</h2>
        <p className="text-gray-600">智能客服系统的核心处理流水线</p>
      </div>

      {/* 流程图 */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-8">
        <div className="flex flex-wrap items-center justify-center gap-4">
          {agentSteps.map((step, index) => (
            <div key={step.id} className="flex items-center">
              <button
                onClick={() => setSelectedStep(step)}
                className={`flex flex-col items-center p-4 rounded-xl transition-all ${
                  selectedStep.id === step.id
                    ? 'ring-2 ring-offset-2 ring-blue-500 bg-blue-50'
                    : 'hover:bg-gray-50'
                }`}
              >
                <div className={`w-14 h-14 ${step.color} rounded-full flex items-center justify-center text-white shadow-lg mb-2`}>
                  {step.icon}
                </div>
                <span className="text-sm font-medium text-gray-900">{step.name}</span>
                <span className="text-xs text-gray-500">Step {step.id}</span>
              </button>
              {index < agentSteps.length - 1 && (
                <ArrowRight className="w-6 h-6 text-gray-400 mx-2 hidden md:block" />
              )}
            </div>
          ))}
        </div>
      </div>

      {/* 详细信息卡片 */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-8">
        <div className="flex items-start gap-4 mb-6">
          <div className={`w-16 h-16 ${selectedStep.color} rounded-2xl flex items-center justify-center text-white shadow-lg flex-shrink-0`}>
            {selectedStep.icon}
          </div>
          <div>
            <h3 className="text-2xl font-bold text-gray-900">{selectedStep.title}</h3>
            <p className="text-lg text-gray-600 mt-1">{selectedStep.description}</p>
          </div>
        </div>

        <div className="bg-gray-50 rounded-xl p-6">
          <h4 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
            <Bot className="w-5 h-5 text-blue-600" />
            处理逻辑详情
          </h4>
          <ul className="space-y-2">
            {selectedStep.details.map((detail, idx) => (
              <li key={idx} className="text-gray-700 text-sm leading-relaxed">
                {detail}
              </li>
            ))}
          </ul>
        </div>

        {/* 数据流示意 */}
        <div className="mt-8 pt-8 border-t border-gray-200">
          <h4 className="font-semibold text-gray-900 mb-4">数据流示意</h4>
          <div className="flex items-center gap-4 text-sm text-gray-600">
            <div className="px-4 py-2 bg-gray-100 rounded-lg">原始工单</div>
            <ArrowRight className="w-4 h-4" />
            <div className={`px-4 py-2 ${selectedStep.color} bg-opacity-10 rounded-lg font-medium`}>
              {selectedStep.name}
            </div>
            <ArrowRight className="w-4 h-4" />
            <div className="px-4 py-2 bg-green-100 text-green-800 rounded-lg flex items-center gap-1">
              <CheckCircle className="w-4 h-4" />
              结构化结果
            </div>
          </div>
        </div>
      </div>

      {/* 成果展示 */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-gradient-to-br from-blue-500 to-blue-600 rounded-xl p-6 text-white">
          <h4 className="text-lg font-semibold mb-2">处理时间优化</h4>
          <p className="text-3xl font-bold">3分钟 → 28秒</p>
          <p className="text-blue-100 text-sm mt-1">平均工单处理时间</p>
        </div>
        <div className="bg-gradient-to-br from-green-500 to-green-600 rounded-xl p-6 text-white">
          <h4 className="text-lg font-semibold mb-2">自动化率</h4>
          <p className="text-3xl font-bold">72%</p>
          <p className="text-green-100 text-sm mt-1">工单自动解决比例</p>
        </div>
        <div className="bg-gradient-to-br from-purple-500 to-purple-600 rounded-xl p-6 text-white">
          <h4 className="text-lg font-semibold mb-2">SLA合规提升</h4>
          <p className="text-3xl font-bold">15% → 2.1%</p>
          <p className="text-purple-100 text-sm mt-1">违约率降低</p>
        </div>
      </div>
    </div>
  )
}
