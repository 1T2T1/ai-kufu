from typing import Dict, Any, List
from models.ticket import Ticket, TicketPriority, CustomerTier, AgentDecision
from agents.base import BaseAgent


class PriorityEvaluatorAgent(BaseAgent):
    """Agent 4: 优先级评估器 - 基于多维度评估输出0-100的紧急分数"""
    
    def __init__(self):
        super().__init__(
            name="PriorityEvaluatorAgent",
            description="基于情绪强度、财务影响、故障扩散风险评估优先级"
        )
    
    async def process(self, ticket: Ticket, context: Dict[str, Any] = None) -> AgentDecision:
        """评估工单优先级"""
        
        # 维度1: 情绪强度评分 (0-25)
        emotion_score = self._evaluate_emotion_intensity(ticket)
        
        # 维度2: 财务影响评分 (0-30)
        financial_score = self._evaluate_financial_impact(ticket)
        
        # 维度3: 故障扩散风险评分 (0-25)
        outage_score = self._evaluate_outage_risk(ticket)
        
        # 维度4: 客户价值评分 (0-20)
        customer_score = self._evaluate_customer_value(ticket)
        
        # 计算总分
        total_score = emotion_score + financial_score + outage_score + customer_score
        
        # 映射到优先级
        priority = self._score_to_priority(total_score)
        
        ticket.priority = priority
        ticket.priority_score = total_score
        
        reasoning = f"""
        优先级评估详情 (总分: {total_score}/100):
        
        1. 情绪强度评分: {emotion_score}/25
           - 检测到的情绪关键词: {len(ticket.entities.emotion_keywords) if ticket.entities else 0}个
           - 紧急程度关键词: {len(ticket.entities.urgency_keywords) if ticket.entities else 0}个
        
        2. 财务影响评分: {financial_score}/30
           - 涉及金额: {ticket.entities.amount if ticket.entities and ticket.entities.amount else '无'}
           - 退款/支付失败风险: {'高' if financial_score > 20 else '中' if financial_score > 10 else '低'}
        
        3. 故障扩散风险: {outage_score}/25
           - 系统级问题: {'是' if outage_score > 15 else '否'}
           - 批量影响可能性: {'高' if 'batch' in ticket.content.lower() or '批量' in ticket.content else '低'}
        
        4. 客户价值评分: {customer_score}/20
           - 客户等级: {ticket.entities.customer_tier.value if ticket.entities and ticket.entities.customer_tier else 'standard'}
        
        最终优先级: {priority.value}
        """
        
        confidence = 0.85 if total_score > 70 or total_score < 30 else 0.7
        
        return self.log_decision(ticket, f"PRIORITY_{priority.value}", confidence, reasoning)
    
    def _evaluate_emotion_intensity(self, ticket: Ticket) -> int:
        """评估情绪强度 (0-25)"""
        score = 0
        
        if not ticket.entities:
            return 10  # 默认中等情绪
        
        # 紧急关键词权重
        urgency_count = len(ticket.entities.urgency_keywords)
        score += min(urgency_count * 3, 12)
        
        # 情绪关键词分析
        for emotion in ticket.entities.emotion_keywords:
            if 'angry' in emotion or '愤怒' in emotion:
                score += 8
            elif 'worried' in emotion or '焦虑' in emotion:
                score += 5
            elif 'urgent' in emotion or '紧急' in emotion:
                score += 6
            elif 'satisfied' in emotion:
                score -= 3  # 满意情绪降低优先级
        
        # 内容长度因子 - 长篇投诉通常更严重
        content_length = len(ticket.content)
        if content_length > 500:
            score += 2
        if content_length > 1000:
            score += 3
        
        return max(0, min(score, 25))
    
    def _evaluate_financial_impact(self, ticket: Ticket) -> int:
        """评估财务影响 (0-30)"""
        score = 0
        
        if not ticket.entities:
            return 5  # 默认低财务影响
        
        # 基于金额的评分
        amount = ticket.entities.amount
        if amount:
            if amount >= 10000:
                score += 20
            elif amount >= 5000:
                score += 15
            elif amount >= 1000:
                score += 10
            elif amount >= 100:
                score += 5
            else:
                score += 2
        
        # 退款请求增加权重
        text = f"{ticket.subject} {ticket.content}".lower()
        if any(kw in text for kw in ['refund', '退款', '退费', 'money back']):
            score += 8
        
        # 支付失败增加权重
        if any(kw in text for kw in ['payment failed', '支付失败', '扣费失败']):
            score += 10
        
        # 发票问题（通常不急，但涉及合规）
        if any(kw in text for kw in ['invoice', '发票']):
            score += 3
        
        return max(0, min(score, 30))
    
    def _evaluate_outage_risk(self, ticket: Ticket) -> int:
        """评估故障扩散风险 (0-25)"""
        score = 0
        text = f"{ticket.subject} {ticket.content}".lower()
        
        # 系统级问题关键词
        system_keywords = ['system down', 'outage', 'service unavailable', '宕机', '系统崩溃', '全线故障']
        if any(kw in text for kw in system_keywords):
            score += 15
        
        # 批量影响关键词
        batch_keywords = ['batch', 'multiple customers', '批量', '多个客户', '全部用户', 'everyone']
        if any(kw in text for kw in batch_keywords):
            score += 10
        
        # 错误代码存在（通常意味着系统问题）
        if ticket.entities and ticket.entities.error_code:
            score += 5
        
        # 支付网关相关（影响面广）
        if any(kw in text for kw in ['payment gateway', '支付网关', 'checkout']):
            score += 8
        
        # API问题（影响集成客户）
        if 'api' in text:
            score += 4
        
        return max(0, min(score, 25))
    
    def _evaluate_customer_value(self, ticket: Ticket) -> int:
        """评估客户价值 (0-20)"""
        score = 0
        
        if not ticket.entities or not ticket.entities.customer_tier:
            return 5  # 默认标准客户
        
        tier_scores = {
            CustomerTier.ENTERPRISE: 20,
            CustomerTier.BUSINESS: 15,
            CustomerTier.PREMIUM: 10,
            CustomerTier.STANDARD: 5,
            CustomerTier.FREE: 2
        }
        
        return tier_scores.get(ticket.entities.customer_tier, 5)
    
    def _score_to_priority(self, score: int) -> TicketPriority:
        """将分数映射到优先级"""
        if score >= 80:
            return TicketPriority.P1_CRITICAL
        elif score >= 60:
            return TicketPriority.P2_HIGH
        elif score >= 35:
            return TicketPriority.P3_MEDIUM
        else:
            return TicketPriority.P4_LOW
