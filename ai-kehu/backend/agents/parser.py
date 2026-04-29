import re
from typing import Dict, Any, List
from models.ticket import Ticket, ExtractedEntities, CustomerTier, AgentDecision
from agents.base import BaseAgent


class ParserAgent(BaseAgent):
    """Agent 1: 解析器 - 提取非结构化文本中的实体"""
    
    def __init__(self):
        super().__init__(
            name="ParserAgent",
            description="提取工单中的关键实体（客户等级、金额、错误代码、情绪词）"
        )
        # 定义模式匹配规则
        self.emotion_patterns = {
            'urgent': ['紧急', 'urgent', 'immediately', 'asap', 'critical', '严重'],
            'angry': ['生气', '愤怒', 'angry', 'furious', 'terrible', 'awful', 'frustrated'],
            'worried': ['担心', '焦虑', 'worried', 'concerned', 'anxious', 'nervous'],
            'satisfied': ['满意', '感谢', 'satisfied', 'thank', 'appreciate', 'great']
        }
        
        self.error_patterns = [
            r'ERROR[_-]?\d+',
            r'ERR[_-]?\d+',
            r'CODE[_-]?\d+',
            r'错误码[:：]\s*(\w+)',
            r'error\s*[:#]\s*(\w+)',
            r'#\d{3,5}',
        ]
    
    async def process(self, ticket: Ticket, context: Dict[str, Any] = None) -> AgentDecision:
        """解析工单内容，提取实体"""
        content = ticket.content.lower()
        subject = ticket.subject.lower()
        combined_text = f"{subject} {content}"
        
        # 提取客户等级
        customer_tier = self._extract_customer_tier(combined_text, ticket.customer_id)
        
        # 提取金额
        amount = self._extract_amount(combined_text)
        
        # 提取错误代码
        error_code = self._extract_error_code(combined_text)
        
        # 提取情绪关键词
        emotion_keywords = self._extract_emotion_keywords(combined_text)
        
        # 提取紧急程度关键词
        urgency_keywords = self._extract_urgency_keywords(combined_text)
        
        # 提取产品提及
        product_mentions = self._extract_product_mentions(combined_text)
        
        entities = ExtractedEntities(
            customer_tier=customer_tier,
            amount=amount,
            error_code=error_code,
            emotion_keywords=emotion_keywords,
            urgency_keywords=urgency_keywords,
            product_mentions=product_mentions
        )
        
        ticket.entities = entities
        
        reasoning = f"""
        解析结果:
        - 客户等级: {customer_tier.value if customer_tier else '未识别'}
        - 金额: {amount if amount else '未提及'}
        - 错误代码: {error_code if error_code else '未提及'}
        - 情绪词: {', '.join(emotion_keywords) if emotion_keywords else '无'}
        - 紧急词: {', '.join(urgency_keywords) if urgency_keywords else '无'}
        - 产品提及: {', '.join(product_mentions) if product_mentions else '无'}
        """
        
        confidence = 0.9 if (customer_tier or amount or error_code) else 0.6
        
        return self.log_decision(ticket, "ENTITY_EXTRACTION_COMPLETE", confidence, reasoning)
    
    def _extract_customer_tier(self, text: str, customer_id: str) -> CustomerTier:
        """根据文本内容和客户ID推断客户等级"""
        # 基于关键词匹配
        if any(kw in text for kw in ['enterprise', '企业版', '大客户', 'vip']):
            return CustomerTier.ENTERPRISE
        elif any(kw in text for kw in ['business', '商业版', '专业版', 'pro']):
            return CustomerTier.BUSINESS
        elif any(kw in text for kw in ['premium', '高级版', 'plus']):
            return CustomerTier.PREMIUM
        
        # 基于客户ID模式推断（模拟）
        if customer_id.startswith('ENT'):
            return CustomerTier.ENTERPRISE
        elif customer_id.startswith('BUS'):
            return CustomerTier.BUSINESS
        elif customer_id.startswith('PRE'):
            return CustomerTier.PREMIUM
        
        return CustomerTier.STANDARD
    
    def _extract_amount(self, text: str) -> float:
        """提取金额信息"""
        # 匹配货币金额模式
        patterns = [
            r'\$\s*(\d+(?:\.\d{2})?)',
            r'¥\s*(\d+(?:\.\d{2})?)',
            r'(\d+(?:\.\d{2})?)\s*dollars?',
            r'(\d+(?:\.\d{2})?)\s*yuan',
            r'金额[:：]\s*(\d+(?:\.\d{2})?)',
            r'payment\s+of\s+(\d+(?:\.\d{2})?)',
            r'refund\s+(?:of\s+)?\$?\s*(\d+(?:\.\d{2})?)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    return float(match.group(1))
                except ValueError:
                    continue
        return None
    
    def _extract_error_code(self, text: str) -> str:
        """提取错误代码"""
        for pattern in self.error_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0).upper()
        return None
    
    def _extract_emotion_keywords(self, text: str) -> List[str]:
        """提取情绪关键词"""
        found_keywords = []
        for emotion, keywords in self.emotion_patterns.items():
            for kw in keywords:
                if kw.lower() in text:
                    found_keywords.append(f"{emotion}:{kw}")
        return found_keywords[:5]  # 最多返回5个
    
    def _extract_urgency_keywords(self, text: str) -> List[str]:
        """提取紧急程度关键词"""
        urgency_keywords = [
            'urgent', 'immediately', 'asap', 'critical', 'emergency',
            '紧急', '立即', '马上', '严重', '关键', '重要',
            'system down', 'outage', 'down', 'not working', 'broken',
            'system crash', '宕机', '崩溃', '无法使用', '不能用'
        ]
        found = [kw for kw in urgency_keywords if kw.lower() in text]
        return found[:5]
    
    def _extract_product_mentions(self, text: str) -> List[str]:
        """提取提及的产品/服务"""
        products = [
            ('dashboard', '控制面板'),
            ('api', 'API接口'),
            ('payment gateway', '支付网关'),
            ('billing', '计费系统'),
            ('integration', '集成'),
            ('webhook', 'Webhook'),
            ('sso', '单点登录'),
            ('reporting', '报表'),
            ('analytics', '分析'),
        ]
        found = []
        for eng, chn in products:
            if eng in text or chn in text:
                found.append(eng)
        return found
