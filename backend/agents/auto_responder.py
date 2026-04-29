from typing import Dict, Any
from models.ticket import Ticket, TicketCategory, AgentDecision
from agents.base import BaseAgent


class AutoResponderAgent(BaseAgent):
    """Agent 3: 自动回复器 - 处理标准问题，调用知识库生成回复"""
    
    def __init__(self):
        super().__init__(
            name="AutoResponderAgent",
            description="处理标准问题，自动生成回复"
        )
        self.knowledge_base = self._init_knowledge_base()
        self.auto_resolvable_categories = [
            TicketCategory.PASSWORD_RESET,
            TicketCategory.BILLING_QUERY,
        ]
    
    def _init_knowledge_base(self) -> Dict[str, Any]:
        """初始化知识库"""
        return {
            TicketCategory.PASSWORD_RESET: {
                'templates': [
                    {
                        'conditions': ['forgot', '忘记'],
                        'response': '''您好，

我们已收到您的密码重置请求。请按以下步骤操作：

1. 点击登录页面的"忘记密码"链接
2. 输入您的邮箱地址: {customer_email}
3. 查收重置邮件（5分钟内送达）
4. 点击邮件中的链接设置新密码

注意事项：
- 重置链接有效期为24小时
- 新密码需包含至少8个字符，包括大小写字母和数字
- 如未收到邮件，请检查垃圾邮件文件夹

如需进一步帮助，请回复此工单。'''
                    },
                    {
                        'conditions': ['reset', '重置'],
                        'response': '''您好，

我们已为您启动密码重置流程。

请访问以下链接重置密码：
{reset_link}

该链接将在24小时后失效。

如有任何疑问，请随时联系我们。'''
                    }
                ],
                'default_response': '''您好，

关于密码重置的协助：

方法一（推荐）：
1. 访问 {portal_url}
2. 点击"忘记密码"
3. 输入 {customer_email}
4. 按提示完成验证

方法二：
如果您无法访问邮箱，请联系人工客服验证身份后重置。

参考文档：[密码重置指南]({help_doc_url})'''
            },
            TicketCategory.BILLING_QUERY: {
                'templates': [
                    {
                        'conditions': ['invoice', '发票'],
                        'response': '''您好，

关于发票申请，我们已为您记录以下信息：

发票类型：{invoice_type}
金额：{amount}
申请状态：处理中

发票将在3-5个工作日内发送至您的注册邮箱。
您可以在[账单中心]({billing_url})查看进度。'''
                    },
                    {
                        'conditions': ['refund', '退款'],
                        'response': '''您好，

您的退款申请已收到，详情如下：

退款金额：{amount}
原支付方式：{payment_method}
预计到账时间：5-10个工作日

退款进度查询：[账户中心]({account_url})

如有疑问，请联系财务部门。'''
                    }
                ],
                'default_response': '''您好，

关于您的账单问题，请参考以下信息：

1. 账单查询：[账单中心]({billing_url})
2. 支付方式管理：[支付设置]({payment_settings})
3. 发票申请：[发票中心]({invoice_url})

如需人工协助，请提供具体账单周期和问题描述。'''
            },
            TicketCategory.TECHNICAL_ISSUE: {
                'default_response': None  # 技术问题不自动回复，需要人工处理
            }
        }
    
    async def process(self, ticket: Ticket, context: Dict[str, Any] = None) -> AgentDecision:
        """处理工单并生成自动回复"""
        
        # 检查是否可以自动处理
        if not self._can_auto_resolve(ticket):
            return self.log_decision(
                ticket,
                "CANNOT_AUTO_RESOLVE",
                0.9,
                f"类别 {ticket.category.value} 或高紧急度工单需要人工处理"
            )
        
        # 生成回复
        reply = self._generate_reply(ticket)
        
        if reply:
            ticket.auto_reply = reply
            ticket.status = "auto_resolved"
            
            reasoning = f"""
            自动回复已生成:
            - 工单类别: {ticket.category.value}
            - 回复长度: {len(reply)} 字符
            - 基于知识库模板生成
            
            回复内容预览:
            {reply[:200]}...
            """
            
            return self.log_decision(ticket, "AUTO_REPLY_GENERATED", 0.85, reasoning)
        else:
            return self.log_decision(
                ticket,
                "NO_TEMPLATE_MATCH",
                0.7,
                "未找到匹配的知识库模板，需要人工处理"
            )
    
    def _can_auto_resolve(self, ticket: Ticket) -> bool:
        """判断是否可以自动解决"""
        # 检查类别
        if ticket.category not in self.auto_resolvable_categories:
            return False
        
        # 检查优先级 - P1和P2不自动处理
        if ticket.priority in ['P1', 'P2']:
            return False
        
        # 检查情绪 - 愤怒的客户需要人工处理
        if ticket.entities and ticket.entities.emotion_keywords:
            angry_keywords = ['angry', 'furious', 'outraged', '愤怒', '生气']
            if any(any(ak in e for ak in angry_keywords) for e in ticket.entities.emotion_keywords):
                return False
        
        return True
    
    def _generate_reply(self, ticket: Ticket) -> str:
        """基于工单生成回复"""
        category_config = self.knowledge_base.get(ticket.category)
        if not category_config:
            return None
        
        content = ticket.content.lower()
        subject = ticket.subject.lower()
        
        # 尝试匹配模板
        templates = category_config.get('templates', [])
        for template in templates:
            conditions = template['conditions']
            if any(cond in content or cond in subject for cond in conditions):
                return self._fill_template(template['response'], ticket)
        
        # 使用默认回复
        default = category_config.get('default_response')
        if default:
            return self._fill_template(default, ticket)
        
        return None
    
    def _fill_template(self, template: str, ticket: Ticket) -> str:
        """填充模板变量"""
        variables = {
            'customer_email': ticket.customer_email,
            'customer_name': ticket.customer_name,
            'portal_url': 'https://portal.example.com',
            'reset_link': f'https://portal.example.com/reset?token=demo_{ticket.id}',
            'help_doc_url': 'https://docs.example.com/password-reset',
            'billing_url': 'https://portal.example.com/billing',
            'payment_settings': 'https://portal.example.com/payment-settings',
            'invoice_url': 'https://portal.example.com/invoices',
            'account_url': 'https://portal.example.com/account',
            'invoice_type': '增值税专用发票' if ticket.entities and ticket.entities.amount and ticket.entities.amount > 1000 else '普通发票',
            'amount': f"${ticket.entities.amount}" if ticket.entities and ticket.entities.amount else '待确认',
            'payment_method': '信用卡'  # 模拟数据
        }
        
        try:
            return template.format(**variables)
        except KeyError as e:
            # 如果有变量缺失，返回简化版本
            return f"""您好 {ticket.customer_name}，

感谢您的联系。我们已收到您关于"{ticket.subject}"的请求。

我们正在进行审核，并会尽快为您提供解决方案。

如有紧急需求，请联系客服热线。

谢谢！
客服团队"""
