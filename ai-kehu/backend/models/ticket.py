from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class TicketStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    AUTO_RESOLVED = "auto_resolved"
    ESCALATED = "escalated"
    RESOLVED = "resolved"


class TicketPriority(str, Enum):
    P1_CRITICAL = "P1"
    P2_HIGH = "P2"
    P3_MEDIUM = "P3"
    P4_LOW = "P4"


class TicketCategory(str, Enum):
    PASSWORD_RESET = "password_reset"
    BILLING_QUERY = "billing_query"
    TECHNICAL_ISSUE = "technical_issue"
    FEATURE_REQUEST = "feature_request"
    COMPLAINT = "complaint"
    SALES_INQUIRY = "sales_inquiry"
    REFUND_REQUEST = "refund_request"
    OTHER = "other"


class CustomerTier(str, Enum):
    ENTERPRISE = "enterprise"
    BUSINESS = "business"
    PREMIUM = "premium"
    STANDARD = "standard"
    FREE = "free"


class ExtractedEntities(BaseModel):
    customer_tier: Optional[CustomerTier] = None
    amount: Optional[float] = None
    error_code: Optional[str] = None
    emotion_keywords: List[str] = []
    urgency_keywords: List[str] = []
    product_mentions: List[str] = []


class AgentDecision(BaseModel):
    agent_name: str
    decision: str
    confidence: float
    reasoning: str
    timestamp: datetime = Field(default_factory=datetime.now)


class Ticket(BaseModel):
    id: str
    customer_id: str
    customer_email: str
    customer_name: str
    subject: str
    content: str
    timestamp: datetime
    status: TicketStatus = TicketStatus.PENDING
    category: Optional[TicketCategory] = None
    priority: Optional[TicketPriority] = None
    priority_score: Optional[int] = None  # 0-100
    entities: Optional[ExtractedEntities] = None
    agent_decisions: List[AgentDecision] = []
    auto_reply: Optional[str] = None
    assigned_team: Optional[str] = None
    assigned_agent: Optional[str] = None
    resolution_time: Optional[float] = None  # in seconds
    metadata: Dict[str, Any] = {}


class TicketCreate(BaseModel):
    customer_id: str
    customer_email: str
    customer_name: str
    subject: str
    content: str


class TicketResponse(BaseModel):
    ticket: Ticket
    processing_steps: List[Dict[str, Any]]


class DashboardStats(BaseModel):
    total_tickets: int
    auto_resolved_count: int
    escalated_count: int
    avg_processing_time: float
    sla_compliance_rate: float
    category_distribution: Dict[str, int]
    priority_distribution: Dict[str, int]
    hourly_volume: List[Dict[str, Any]]
