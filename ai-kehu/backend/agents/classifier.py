from typing import Dict, Any, List
from models.ticket import Ticket, TicketCategory, AgentDecision
from agents.base import BaseAgent


class ClassifierAgent(BaseAgent):
    """Agent 2: 分类器 - 执行长链推理进行分类"""
    
    def __init__(self):
        super().__init__(
            name="ClassifierAgent",
            description="执行长链推理，跨上下文关联判断工单类型"
        )
        self.knowledge_base = self._init_knowledge_base()
    
    def _init_knowledge_base(self) -> Dict[str, Any]:
        """初始化知识库规则"""
        return {
            'patterns': {
                TicketCategory.PASSWORD_RESET: {
                    'keywords': ['password', 'reset', 'forgot', 'login', '密码', '重置', '忘记'],
                    'confidence_boost': 1.0,
                    'requires_urgency': False
                },
                TicketCategory.BILLING_QUERY: {
                    'keywords': ['bill', 'invoice', 'charge', 'payment', 'refund', '发票', '账单', '付款', '扣费'],
                    'confidence_boost': 1.0,
                    'requires_urgency': True
                },
                TicketCategory.TECHNICAL_ISSUE: {
                    'keywords': ['error', 'bug', 'crash', 'not working', 'failed', 'issue', 'problem',
                                '错误', 'bug', '崩溃', '无法', '失败', '问题'],
                    'confidence_boost': 1.0,
                    'requires_urgency': True
                },
                TicketCategory.COMPLAINT: {
                    'keywords': ['complaint', 'disappointed', 'terrible', 'unacceptable', 'outraged',
                                '投诉', '失望', '糟糕', ' unacceptable', '愤怒'],
                    'confidence_boost': 0.9,
                    'requires_urgency': True
                },
                TicketCategory.FEATURE_REQUEST: {
                    'keywords': ['feature', 'suggestion', 'enhancement', 'improvement', 'add',
                                '功能', '建议', '增强', '改进', '添加'],
                    'confidence_boost': 0.8,
                    'requires_urgency': False
                },
                TicketCategory.SALES_INQUIRY: {
                    'keywords': ['pricing', 'quote', 'plan', 'subscription', 'upgrade', 'purchase',
                                '价格', '报价', '套餐', '订阅', '升级', '购买'],
                    'confidence_boost': 0.9,
                    'requires_urgency': False
                },
                TicketCategory.REFUND_REQUEST: {
                    'keywords': ['refund', 'money back', 'cancel subscription', '退费', '退款', '取消订阅'],
                    'confidence_boost': 1.0,
                    'requires_urgency': True
                }
            }
        }
    
    async def process(self, ticket: Ticket, context: Dict[str, Any] = None) -> AgentDecision:
        """执行长链推理进行分类"""
        content = ticket.content.lower()
        subject = ticket.subject.lower()
        combined_text = f"{subject} {content}"
        
        # 步骤1: 初始模式匹配
        category_scores = self._initial_pattern_matching(combined_text)
        
        # 步骤2: 上下文关联分析
        category_scores = self._contextual_analysis(ticket, category_scores)
        
        # 步骤3: 实体关联推理
        category_scores = self._entity_association_reasoning(ticket, category_scores)
        
        # 步骤4: 历史工单关联（模拟）
        category_scores = self._historical_correlation(ticket, category_scores)
        
        # 步骤5: 最终决策
        best_category, confidence, reasoning = self._final_decision(
            ticket, category_scores
        )
        
        ticket.category = best_category
        
        return self.log_decision(ticket, f"CLASSIFIED_AS_{best_category.value}", confidence, reasoning)
    
    def _initial_pattern_matching(self, text: str) -> Dict[TicketCategory, float]:
        """步骤1: 基于关键词的初始匹配"""
        scores = {category: 0.0 for category in TicketCategory}
        
        for category, config in self.knowledge_base['patterns'].items():
            score = 0.0
            for keyword in config['keywords']:
                if keyword in text:
                    score += 0.2
            scores[category] = min(score * config['confidence_boost'], 0.8)
        
        return scores
    
    def _contextual_analysis(self, ticket: Ticket, scores: Dict[TicketCategory, float]) -> Dict[TicketCategory, float]:
        """步骤2: 基于上下文的分析调整"""
        text = f"{ticket.subject} {ticket.content}".lower()
        
        # 如果包含"支付失败"相关内容，提升技术问题和账单查询的权重
        if any(phrase in text for phrase in ['payment failed', '支付失败', 'charge failed']):
            scores[TicketCategory.TECHNICAL_ISSUE] += 0.3
            scores[TicketCategory.BILLING_QUERY] += 0.2
        
        # 如果提到"批量"或"多个客户"，提升投诉权重
        if any(phrase in text for phrase in ['batch', 'multiple customers', '批量', '多个客户']):
            scores[TicketCategory.COMPLAINT] += 0.4
            scores[TicketCategory.TECHNICAL_ISSUE] += 0.3
        
        # 如果涉及金额且情绪激动，可能是账单投诉
        if ticket.entities and ticket.entities.amount and ticket.entities.emotion_keywords:
            if any('angry' in e or 'complaint' in e.lower() for e in ticket.entities.emotion_keywords):
                scores[TicketCategory.COMPLAINT] += 0.3
                scores[TicketCategory.BILLING_QUERY] += 0.2
        
        # 如果提到错误代码，大概率是技术问题
        if ticket.entities and ticket.entities.error_code:
            scores[TicketCategory.TECHNICAL_ISSUE] += 0.4
        
        return scores
    
    def _entity_association_reasoning(self, ticket: Ticket, scores: Dict[TicketCategory, float]) -> Dict[TicketCategory, float]:
        """步骤3: 基于提取实体的关联推理"""
        if not ticket.entities:
            return scores
        
        # 客户等级关联
        if ticket.entities.customer_tier:
            tier = ticket.entities.customer_tier.value
            # 企业客户的技术问题更紧急
            if tier == 'enterprise':
                if scores[TicketCategory.TECHNICAL_ISSUE] > 0.3:
                    scores[TicketCategory.TECHNICAL_ISSUE] += 0.1
            # 高等级客户的投诉更严重
            if tier in ['enterprise', 'business']:
                if scores[TicketCategory.COMPLAINT] > 0.3:
                    scores[TicketCategory.COMPLAINT] += 0.15
        
        # 紧急关键词关联
        if ticket.entities.urgency_keywords:
            urgency_count = len(ticket.entities.urgency_keywords)
            # 有紧急关键词的非标准问题更可能是技术故障
            if scores[TicketCategory.TECHNICAL_ISSUE] > 0.3:
                scores[TicketCategory.TECHNICAL_ISSUE] += min(urgency_count * 0.05, 0.2)
        
        return scores
    
    def _historical_correlation(self, ticket: Ticket, scores: Dict[TicketCategory, float]) -> Dict[TicketCategory, float]:
        """步骤4: 模拟历史工单关联分析"""
        # 模拟：检查同一客户是否在短时间内提交了多个相似工单
        # 在实际系统中，这里会查询数据库
        
        text = f"{ticket.subject} {ticket.content}".lower()
        
        # 模拟：如果提到"重复"或"再次"，可能是历史问题复发
        if any(kw in text for kw in ['again', 'repeated', 'still', '再次', '又', '还是']):
            # 问题复发提升技术问题或投诉的可能性
            if scores[TicketCategory.TECHNICAL_ISSUE] > 0.3:
                scores[TicketCategory.TECHNICAL_ISSUE] += 0.15
            if scores[TicketCategory.COMPLAINT] > 0.3:
                scores[TicketCategory.COMPLAINT] += 0.1
        
        # 模拟：支付相关问题的批量爆发检测
        if 'payment gateway' in text or '支付网关' in text:
            # 模拟检测：如果当前时间接近整点，模拟批量投诉检测
            import datetime
            now = datetime.datetime.now()
            if now.minute < 10:  # 模拟检测到批量问题
                scores[TicketCategory.COMPLAINT] += 0.2
                scores[TicketCategory.TECHNICAL_ISSUE] += 0.25
        
        return scores
    
    def _final_decision(self, ticket: Ticket, scores: Dict[TicketCategory, float]) -> tuple:
        """步骤5: 做出最终分类决策"""
        # 归一化分数
        max_score = max(scores.values())
        if max_score > 0:
            normalized_scores = {k: min(v/max_score, 1.0) for k, v in scores.items()}
        else:
            normalized_scores = scores
        
        # 选择最高分的类别
        best_category = max(normalized_scores, key=normalized_scores.get)
        confidence = normalized_scores[best_category]
        
        # 构建推理说明
        reasoning_steps = [
            f"1. 初始模式匹配: {self._get_top_categories(scores, 3)}",
            f"2. 上下文分析: 检测到{len(ticket.entities.urgency_keywords) if ticket.entities else 0}个紧急关键词",
        ]
        
        if ticket.entities:
            reasoning_steps.append(
                f"3. 实体关联: 客户等级={ticket.entities.customer_tier.value}, "
                f"错误代码={'有' if ticket.entities.error_code else '无'}"
            )
        
        reasoning_steps.append(
            f"4. 最终决策: {best_category.value} (置信度={confidence:.2f})"
        )
        
        reasoning = "\n".join(reasoning_steps)
        
        return best_category, confidence, reasoning
    
    def _get_top_categories(self, scores: Dict[TicketCategory, float], n: int) -> str:
        """获取前N个最高分的类别"""
        sorted_items = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        top_n = sorted_items[:n]
        return ", ".join([f"{cat.value}({score:.2f})" for cat, score in top_n])
