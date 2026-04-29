import uuid
import time
from datetime import datetime
from typing import Dict, List, Optional, Any
from models.ticket import (
    Ticket, TicketCreate, TicketResponse, 
    TicketStatus, DashboardStats
)
from agents.parser import ParserAgent
from agents.classifier import ClassifierAgent
from agents.auto_responder import AutoResponderAgent
from agents.priority_evaluator import PriorityEvaluatorAgent
from agents.router import RouterAgent


class TicketService:
    """工单服务 - 协调多Agent处理流程"""
    
    def __init__(self):
        self.tickets: Dict[str, Ticket] = {}
        self.agents = {
            'parser': ParserAgent(),
            'classifier': ClassifierAgent(),
            'auto_responder': AutoResponderAgent(),
            'priority_evaluator': PriorityEvaluatorAgent(),
            'router': RouterAgent()
        }
    
    async def create_ticket(self, ticket_data: TicketCreate) -> TicketResponse:
        """创建并处理新工单"""
        # 创建工单对象
        ticket = Ticket(
            id=f"TKT-{uuid.uuid4().hex[:8].upper()}",
            customer_id=ticket_data.customer_id,
            customer_email=ticket_data.customer_email,
            customer_name=ticket_data.customer_name,
            subject=ticket_data.subject,
            content=ticket_data.content,
            timestamp=datetime.now(),
            status=TicketStatus.PENDING
        )
        
        processing_steps = []
        start_time = time.time()
        
        try:
            # Step 1: Parser Agent - 解析实体
            step_start = time.time()
            await self.agents['parser'].process(ticket)
            processing_steps.append({
                'step': 1,
                'agent': 'ParserAgent',
                'action': 'ENTITY_EXTRACTION',
                'duration': round(time.time() - step_start, 3),
                'result': {
                    'customer_tier': ticket.entities.customer_tier.value if ticket.entities and ticket.entities.customer_tier else None,
                    'amount': ticket.entities.amount if ticket.entities else None,
                    'error_code': ticket.entities.error_code if ticket.entities else None,
                    'emotion_keywords': ticket.entities.emotion_keywords if ticket.entities else []
                }
            })
            
            # Step 2: Classifier Agent - 分类
            step_start = time.time()
            await self.agents['classifier'].process(ticket)
            processing_steps.append({
                'step': 2,
                'agent': 'ClassifierAgent',
                'action': 'CLASSIFICATION',
                'duration': round(time.time() - step_start, 3),
                'result': {
                    'category': ticket.category.value if ticket.category else None,
                    'reasoning': ticket.agent_decisions[-1].reasoning if ticket.agent_decisions else None
                }
            })
            
            # Step 3: Priority Evaluator - 优先级评估
            step_start = time.time()
            await self.agents['priority_evaluator'].process(ticket)
            processing_steps.append({
                'step': 3,
                'agent': 'PriorityEvaluatorAgent',
                'action': 'PRIORITY_EVALUATION',
                'duration': round(time.time() - step_start, 3),
                'result': {
                    'priority': ticket.priority.value if ticket.priority else None,
                    'priority_score': ticket.priority_score
                }
            })
            
            # Step 4: Auto Responder - 尝试自动回复
            step_start = time.time()
            auto_response = await self.agents['auto_responder'].process(ticket)
            processing_steps.append({
                'step': 4,
                'agent': 'AutoResponderAgent',
                'action': 'AUTO_RESPONSE_ATTEMPT',
                'duration': round(time.time() - step_start, 3),
                'result': {
                    'can_auto_resolve': ticket.status == TicketStatus.AUTO_RESOLVED,
                    'has_reply': ticket.auto_reply is not None
                }
            })
            
            # Step 5: Router - 路由决策
            step_start = time.time()
            await self.agents['router'].process(ticket)
            processing_steps.append({
                'step': 5,
                'agent': 'RouterAgent',
                'action': 'ROUTING',
                'duration': round(time.time() - step_start, 3),
                'result': {
                    'assigned_team': ticket.assigned_team,
                    'assigned_agent': ticket.assigned_agent,
                    'final_status': ticket.status.value
                }
            })
            
            # 记录总处理时间
            ticket.resolution_time = time.time() - start_time
            
        except Exception as e:
            processing_steps.append({
                'step': 'error',
                'error': str(e),
                'message': '处理过程中发生错误'
            })
            ticket.status = TicketStatus.ESCALATED
        
        # 保存工单
        self.tickets[ticket.id] = ticket
        
        return TicketResponse(ticket=ticket, processing_steps=processing_steps)
    
    def get_ticket(self, ticket_id: str) -> Optional[Ticket]:
        """获取单个工单"""
        return self.tickets.get(ticket_id)
    
    def get_all_tickets(self, limit: int = 100) -> List[Ticket]:
        """获取所有工单"""
        sorted_tickets = sorted(
            self.tickets.values(),
            key=lambda x: x.timestamp,
            reverse=True
        )
        return sorted_tickets[:limit]
    
    def get_dashboard_stats(self) -> DashboardStats:
        """获取仪表盘统计数据"""
        tickets_list = list(self.tickets.values())
        
        total = len(tickets_list)
        if total == 0:
            return DashboardStats(
                total_tickets=0,
                auto_resolved_count=0,
                escalated_count=0,
                avg_processing_time=0,
                sla_compliance_rate=100.0,
                category_distribution={},
                priority_distribution={},
                hourly_volume=[]
            )
        
        # 统计状态
        auto_resolved = sum(1 for t in tickets_list if t.status == TicketStatus.AUTO_RESOLVED)
        escalated = sum(1 for t in tickets_list if t.status == TicketStatus.ESCALATED)
        
        # 平均处理时间
        processing_times = [
            t.resolution_time for t in tickets_list 
            if t.resolution_time is not None
        ]
        avg_time = sum(process_times) / len(process_times) if processing_times else 0
        
        # SLA合规率 (假设P1工单应在1小时内响应，P2在4小时内)
        sla_violations = 0
        for t in tickets_list:
            if t.priority == 'P1' and t.resolution_time and t.resolution_time > 3600:
                sla_violations += 1
            elif t.priority == 'P2' and t.resolution_time and t.resolution_time > 14400:
                sla_violations += 1
        
        sla_compliance = ((total - sla_violations) / total * 100) if total > 0 else 100
        
        # 类别分布
        category_dist = {}
        for t in tickets_list:
            cat = t.category.value if t.category else 'unknown'
            category_dist[cat] = category_dist.get(cat, 0) + 1
        
        # 优先级分布
        priority_dist = {}
        for t in tickets_list:
            pri = t.priority.value if t.priority else 'unknown'
            priority_dist[pri] = priority_dist.get(pri, 0) + 1
        
        # 每小时工单量（最近24小时）
        from datetime import timedelta
        now = datetime.now()
        hourly_vol = []
        for i in range(24):
            hour_start = now - timedelta(hours=i+1)
            hour_end = now - timedelta(hours=i)
            count = sum(1 for t in tickets_list if hour_start <= t.timestamp < hour_end)
            hourly_vol.append({
                'hour': hour_start.strftime('%H:00'),
                'count': count
            })
        hourly_vol.reverse()
        
        return DashboardStats(
            total_tickets=total,
            auto_resolved_count=auto_resolved,
            escalated_count=escalated,
            avg_processing_time=round(avg_time, 2),
            sla_compliance_rate=round(sla_compliance, 1),
            category_distribution=category_dist,
            priority_distribution=priority_dist,
            hourly_volume=hourly_vol
        )
    
    def generate_demo_tickets(self, count: int = 20) -> List[Ticket]:
        """生成演示工单数据"""
        import random
        
        demo_contents = [
            {
                'subject': '忘记密码无法登录',
                'content': '我忘记了我的账户密码，尝试重置但没有收到邮件。请帮助我恢复访问权限。邮箱是注册时的邮箱。',
                'customer_id': 'STD-001',
                'tier': 'standard'
            },
            {
                'subject': '支付失败 - 紧急',
                'content': '我们的支付网关显示ERROR_5023错误，客户无法完成付款。这是关键业务问题，请立即处理！',
                'customer_id': 'ENT-001',
                'tier': 'enterprise'
            },
            {
                'subject': '发票申请',
                'content': '我需要申请上个月服务费的增值税专用发票，金额$5,000。请协助处理。',
                'customer_id': 'BUS-001',
                'tier': 'business'
            },
            {
                'subject': '系统宕机投诉',
                'content': '非常失望！系统在过去2小时内完全无法访问，这严重影响了我们的业务运营。我们需要解释和赔偿。',
                'customer_id': 'ENT-002',
                'tier': 'enterprise'
            },
            {
                'subject': 'API集成问题',
                'content': '我们的开发团队在调用用户数据API时遇到错误，返回代码#10456。请技术支持协助排查。',
                'customer_id': 'BUS-002',
                'tier': 'business'
            },
            {
                'subject': '退款请求',
                'content': '由于服务不符合预期，我请求退还本月订阅费用$299。请参考我们的服务协议第3条。',
                'customer_id': 'PRE-001',
                'tier': 'premium'
            },
            {
                'subject': '功能建议',
                'content': '建议增加数据导出为Excel格式的功能，这对我们的月度报告很有帮助。',
                'customer_id': 'STD-002',
                'tier': 'standard'
            },
            {
                'subject': '账单疑问',
                'content': '本月账单金额比预期高$150，能否提供详细的使用量明细？',
                'customer_id': 'BUS-003',
                'tier': 'business'
            },
            {
                'subject': '批量用户无法访问 - 紧急',
                'content': 'URGENT: 我们团队有50+用户报告无法访问系统，似乎是SSO单点登录模块故障。需要立即响应！',
                'customer_id': 'ENT-003',
                'tier': 'enterprise'
            },
            {
                'subject': '升级咨询',
                'content': '想了解企业版套餐的价格和功能，我们团队有30人需要使用。',
                'customer_id': 'PRE-002',
                'tier': 'premium'
            }
        ]
        
        created_tickets = []
        for i in range(count):
            data = random.choice(demo_contents)
            
            ticket_create = TicketCreate(
                customer_id=f"{data['customer_id']}-{i}",
                customer_email=f"user{i}@example.com",
                customer_name=f"User {i}",
                subject=data['subject'],
                content=data['content']
            )
            
            # 使用run_in_executor来处理异步创建
            import asyncio
            try:
                loop = asyncio.get_event_loop()
                response = loop.run_until_complete(self.create_ticket(ticket_create))
                created_tickets.append(response.ticket)
            except RuntimeError:
                # 如果没有事件循环，创建一个新的
                response = asyncio.run(self.create_ticket(ticket_create))
                created_tickets.append(response.ticket)
        
        return created_tickets


# 单例实例
ticket_service = TicketService()
