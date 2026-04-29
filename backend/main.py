"""
智能客服工单自动分类与优先级路由系统 - FastAPI后端服务
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn

from models.ticket import (
    TicketCreate, TicketResponse, Ticket, DashboardStats
)
from services.ticket_service import ticket_service


# 生命周期管理
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时加载演示数据
    print("🚀 正在初始化智能客服系统...")
    try:
        await ticket_service.create_ticket(TicketCreate(
            customer_id="DEMO-001",
            customer_email="demo@example.com",
            customer_name="Demo User",
            subject="系统演示初始化",
            content="这是一个系统演示工单，用于初始化系统状态。"
        ))
        print("✅ 系统初始化完成")
    except Exception as e:
        print(f"⚠️ 初始化警告: {e}")
    yield
    # 关闭时的清理
    print("👋 系统关闭中...")


# 创建FastAPI应用
app = FastAPI(
    title="智能客服工单自动分类与优先级路由系统",
    description="""
    基于多Agent架构的智能客服系统，实现工单自动分类、优先级评估和智能路由。
    
    ## 核心Agent
    
    - **ParserAgent**: 提取工单中的关键实体
    - **ClassifierAgent**: 执行长链推理进行分类
    - **AutoResponderAgent**: 处理标准问题，自动生成回复
    - **PriorityEvaluatorAgent**: 评估工单优先级(0-100分)
    - **RouterAgent**: 执行加权投票和最终路由决策
    """,
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """根路径 - 系统状态检查"""
    return {
        "status": "running",
        "system": "智能客服工单自动分类与优先级路由系统",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {"status": "healthy"}


@app.post("/api/tickets", response_model=TicketResponse)
async def create_ticket(ticket_data: TicketCreate):
    """
    创建新工单并触发多Agent处理流程
    
    处理流程:
    1. ParserAgent - 解析实体
    2. ClassifierAgent - 分类
    3. PriorityEvaluatorAgent - 评估优先级
    4. AutoResponderAgent - 尝试自动回复
    5. RouterAgent - 路由决策
    """
    try:
        response = await ticket_service.create_ticket(ticket_data)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tickets", response_model=list[Ticket])
async def get_tickets(limit: int = 100):
    """获取所有工单列表"""
    return ticket_service.get_all_tickets(limit)


@app.get("/api/tickets/{ticket_id}")
async def get_ticket(ticket_id: str):
    """获取单个工单详情"""
    ticket = ticket_service.get_ticket(ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    return ticket


@app.get("/api/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats():
    """获取仪表盘统计数据"""
    return ticket_service.get_dashboard_stats()


@app.post("/api/demo/generate")
async def generate_demo_data(count: int = 20):
    """
    生成演示数据
    
    - count: 生成的工单数量 (默认20，最大50)
    """
    if count > 50:
        count = 50
    if count < 1:
        count = 10
    
    import asyncio
    
    # 生成演示工单
    created_tickets = []
    demo_templates = [
        {
            'subject': '忘记密码无法登录',
            'content': '我忘记了我的账户密码，尝试重置但没有收到邮件。请帮助我恢复访问权限。',
            'customer_id_prefix': 'STD'
        },
        {
            'subject': '支付失败 - 紧急',
            'content': '我们的支付网关显示ERROR_5023错误，客户无法完成付款。这是关键业务问题，请立即处理！',
            'customer_id_prefix': 'ENT'
        },
        {
            'subject': '发票申请',
            'content': '我需要申请上个月服务费的增值税专用发票，金额$5,000。请协助处理。',
            'customer_id_prefix': 'BUS'
        },
        {
            'subject': '系统宕机投诉',
            'content': '非常失望！系统在过去2小时内完全无法访问，这严重影响了我们的业务运营。我们需要解释和赔偿。',
            'customer_id_prefix': 'ENT'
        },
        {
            'subject': 'API集成问题',
            'content': '我们的开发团队在调用用户数据API时遇到错误，返回代码#10456。请技术支持协助排查。',
            'customer_id_prefix': 'BUS'
        },
        {
            'subject': '退款请求',
            'content': '由于服务不符合预期，我请求退还本月订阅费用$299。请参考我们的服务协议第3条。',
            'customer_id_prefix': 'PRE'
        },
        {
            'subject': '功能建议',
            'content': '建议增加数据导出为Excel格式的功能，这对我们的月度报告很有帮助。',
            'customer_id_prefix': 'STD'
        },
        {
            'subject': '账单疑问',
            'content': '本月账单金额比预期高$150，能否提供详细的使用量明细？',
            'customer_id_prefix': 'BUS'
        },
        {
            'subject': '批量用户无法访问 - 紧急',
            'content': 'URGENT: 我们团队有50+用户报告无法访问系统，似乎是SSO单点登录模块故障。需要立即响应！',
            'customer_id_prefix': 'ENT'
        },
        {
            'subject': '升级咨询',
            'content': '想了解企业版套餐的价格和功能，我们团队有30人需要使用。',
            'customer_id_prefix': 'PRE'
        }
    ]
    
    for i in range(count):
        import random
        template = random.choice(demo_templates)
        
        ticket_data = TicketCreate(
            customer_id=f"{template['customer_id_prefix']}-{i:03d}",
            customer_email=f"user{i}@example.com",
            customer_name=f"User {i:03d}",
            subject=template['subject'],
            content=template['content']
        )
        
        try:
            response = await ticket_service.create_ticket(ticket_data)
            created_tickets.append({
                'id': response.ticket.id,
                'status': response.ticket.status.value,
                'category': response.ticket.category.value if response.ticket.category else None,
                'priority': response.ticket.priority.value if response.ticket.priority else None
            })
        except Exception as e:
            print(f"创建工单 {i} 失败: {e}")
    
    return {
        "message": f"成功生成 {len(created_tickets)} 个演示工单",
        "count": len(created_tickets),
        "tickets": created_tickets
    }


@app.delete("/api/tickets")
async def clear_all_tickets():
    """清空所有工单（用于测试）"""
    ticket_service.tickets.clear()
    return {"message": "所有工单已清空"}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
