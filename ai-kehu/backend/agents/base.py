from abc import ABC, abstractmethod
from typing import Dict, Any, List
from models.ticket import Ticket, AgentDecision


class BaseAgent(ABC):
    """Agent基类"""
    
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.confidence_threshold = 0.7
    
    @abstractmethod
    async def process(self, ticket: Ticket, context: Dict[str, Any] = None) -> AgentDecision:
        """处理工单并返回决策"""
        pass
    
    def log_decision(self, ticket: Ticket, decision: str, confidence: float, reasoning: str) -> AgentDecision:
        """记录Agent决策"""
        agent_decision = AgentDecision(
            agent_name=self.name,
            decision=decision,
            confidence=confidence,
            reasoning=reasoning
        )
        ticket.agent_decisions.append(agent_decision)
        return agent_decision
