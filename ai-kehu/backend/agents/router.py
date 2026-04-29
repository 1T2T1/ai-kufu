from typing import Dict, Any, List
from models.ticket import Ticket, TicketCategory, TicketPriority, AgentDecision
from agents.base import BaseAgent


class RouterAgent(BaseAgent):
    """Agent 5: 路由仲裁者 - 多Agent冲突时执行加权投票和最终决策"""
    
    def __init__(self):
        super().__init__(
            name="RouterAgent",
            description="执行加权投票和最终路由决策"
        )
        
        # 团队配置
        self.team_assignments = {
            'technical_support': {
                'categories': [
                    TicketCategory.TECHNICAL_ISSUE,
                    TicketCategory.FEATURE_REQUEST
                ],
                'priorities': ['P1', 'P2', 'P3'],
                'agents': ['Tech_Agent_1', 'Tech_Agent_2', 'Tech_Agent_3'],
                'capacity': 100,
                'current_load': 0
            },
            'billing_support': {
                'categories': [
                    TicketCategory.BILLING_QUERY,
                    TicketCategory.REFUND_REQUEST
                ],
                'priorities': ['P1', 'P2', 'P3', 'P4'],
                'agents': ['Billing_Agent_1', 'Billing_Agent_2'],
                'capacity': 80,
                'current_load': 0
            },
            'customer_success': {
                'categories': [
                    TicketCategory.COMPLAINT,
                    TicketCategory.SALES_INQUIRY
                ],
                'priorities': ['P1', 'P2', 'P3'],
                'agents': ['CS_Agent_1', 'CS_Agent_2', 'CS_Agent_3'],
                'capacity': 60,
                'current_load': 0
            },
            'general_support': {
                'categories': [
                    TicketCategory.PASSWORD_RESET,
                    TicketCategory.OTHER
                ],
                'priorities': ['P3', 'P4'],
                'agents': ['General_Agent_1', 'General_Agent_2'],
                'capacity': 120,
                'current_load': 0
            }
        }
        
        # 优先级权重
        self.priority_weights = {
            'P1': 1.0,  # 最高权重
            'P2': 0.8,
            'P3': 0.5,
            'P4': 0.3
        }
    
    async def process(self, ticket: Ticket, context: Dict[str, Any] = None) -> AgentDecision:
        """执行路由决策"""
        
        # 步骤1: 收集所有Agent的决策
        agent_votes = self._collect_agent_votes(ticket)
        
        # 步骤2: 分析冲突（如果有）
        conflicts = self._analyze_conflicts(agent_votes)
        
        # 步骤3: 执行加权投票
        team_scores = self._weighted_voting(ticket, agent_votes, conflicts)
        
        # 步骤4: 选择目标团队和具体Agent
        assigned_team, assigned_agent = self._select_assignment(ticket, team_scores)
        
        # 步骤5: 更新工单状态
        ticket.assigned_team = assigned_team
        ticket.assigned_agent = assigned_agent
        
        if ticket.status != "auto_resolved":
            ticket.status = "escalated"
        
        # 构建决策说明
        reasoning = self._build_reasoning(ticket, agent_votes, conflicts, team_scores, assigned_team)
        
        confidence = 0.9 if not conflicts else 0.75
        
        return self.log_decision(
            ticket,
            f"ROUTED_TO_{assigned_team}",
            confidence,
            reasoning
        )
    
    def _collect_agent_votes(self, ticket: Ticket) -> List[Dict[str, Any]]:
        """收集所有Agent的决策作为投票"""
        votes = []
        for decision in ticket.agent_decisions:
            if decision.agent_name != self.name:  # 排除自己的决策
                votes.append({
                    'agent': decision.agent_name,
                    'decision': decision.decision,
                    'confidence': decision.confidence,
                    'reasoning': decision.reasoning
                })
        return votes
    
    def _analyze_conflicts(self, votes: List[Dict[str, Any]]) -> List[str]:
        """分析Agent之间的冲突"""
        conflicts = []
        
        # 检查是否存在优先级评估冲突（如技术Agent判定P4但销售相关判定P1）
        priority_votes = []
        for vote in votes:
            if 'PRIORITY_' in vote['decision']:
                priority = vote['decision'].replace('PRIORITY_', '')
                priority_votes.append((vote['agent'], priority))
        
        if len(priority_votes) >= 2:
            priorities = [p for _, p in priority_votes]
            if len(set(priorities)) > 1:
                conflicts.append(f"优先级分歧: {priority_votes}")
        
        # 检查路由目标冲突
        routing_votes = []
        for vote in votes:
            if 'CANNOT_AUTO_RESOLVE' in vote['decision'] or 'AUTO_REPLY' in vote['decision']:
                routing_votes.append((vote['agent'], vote['decision']))
        
        if any('CANNOT_AUTO_RESOLVE' in r for _, r in routing_votes) and \
           any('AUTO_REPLY' in r for _, r in routing_votes):
            conflicts.append(f"处理方式分歧: {routing_votes}")
        
        return conflicts
    
    def _weighted_voting(self, ticket: Ticket, votes: List[Dict[str, Any]], conflicts: List[str]) -> Dict[str, float]:
        """执行加权投票计算各团队得分"""
        team_scores = {team: 0.0 for team in self.team_assignments.keys()}
        
        # 基于类别的基础分
        for team, config in self.team_assignments.items():
            if ticket.category in config['categories']:
                team_scores[team] += 0.4  # 类别匹配权重
        
        # 基于优先级的调整
        if ticket.priority:
            priority_weight = self.priority_weights.get(ticket.priority.value, 0.5)
            for team, config in self.team_assignments.items():
                if ticket.priority.value in config['priorities']:
                    team_scores[team] += 0.3 * priority_weight
        
        # 负载均衡调整
        for team, config in self.team_assignments.items():
            load_ratio = config['current_load'] / config['capacity'] if config['capacity'] > 0 else 1
            # 负载高的团队扣分
            team_scores[team] -= load_ratio * 0.2
        
        # 企业客户优先分配给高级支持团队
        if ticket.entities and ticket.entities.customer_tier:
            if ticket.entities.customer_tier.value == 'enterprise':
                team_scores['customer_success'] += 0.2
                team_scores['technical_support'] += 0.15
        
        # Agent投票结果的影响
        for vote in votes:
            # 解析器Agent的高置信度结果增加技术团队权重
            if vote['agent'] == 'ParserAgent' and vote['confidence'] > 0.8:
                if ticket.entities and ticket.entities.error_code:
                    team_scores['technical_support'] += 0.1
            
            # 分类器Agent的结果影响类别匹配
            if vote['agent'] == 'ClassifierAgent' and 'TECHNICAL' in vote['decision']:
                team_scores['technical_support'] += 0.15
        
        return team_scores
    
    def _select_assignment(self, ticket: Ticket, team_scores: Dict[str, float]) -> tuple:
        """选择分配的团队和具体Agent"""
        # 选择得分最高的团队
        best_team = max(team_scores, key=team_scores.get)
        
        # 在团队内选择负载最低的Agent
        team_config = self.team_assignments[best_team]
        # 模拟负载均衡 - 简单轮询
        agent_index = hash(ticket.id) % len(team_config['agents'])
        assigned_agent = team_config['agents'][agent_index]
        
        # 更新团队负载
        team_config['current_load'] += 1
        
        return best_team, assigned_agent
    
    def _build_reasoning(self, ticket: Ticket, votes: List[Dict[str, Any]], 
                        conflicts: List[str], team_scores: Dict[str, float],
                        assigned_team: str) -> str:
        """构建决策说明"""
        reasoning_lines = ["路由决策过程:"]
        
        # 投票汇总
        reasoning_lines.append(f"\n1. Agent投票汇总 ({len(votes)}个):")
        for vote in votes:
            reasoning_lines.append(f"   - {vote['agent']}: {vote['decision']} (置信度{vote['confidence']:.2f})")
        
        # 冲突分析
        if conflicts:
            reasoning_lines.append(f"\n2. 检测到{len(conflicts)}个冲突:")
            for conflict in conflicts:
                reasoning_lines.append(f"   - {conflict}")
            reasoning_lines.append("   → 执行加权投票仲裁")
        else:
            reasoning_lines.append("\n2. 无Agent冲突")
        
        # 团队得分
        reasoning_lines.append("\n3. 团队评分结果:")
        sorted_teams = sorted(team_scores.items(), key=lambda x: x[1], reverse=True)
        for team, score in sorted_teams:
            marker = " ← 选中" if team == assigned_team else ""
            reasoning_lines.append(f"   - {team}: {score:.3f}{marker}")
        
        # 最终决策
        reasoning_lines.append(f"\n4. 最终路由决策:")
        reasoning_lines.append(f"   - 目标团队: {assigned_team}")
        reasoning_lines.append(f"   - 分配Agent: {ticket.assigned_agent}")
        reasoning_lines.append(f"   - 工单状态: {ticket.status}")
        
        if ticket.status == "auto_resolved":
            reasoning_lines.append(f"   - 已生成自动回复")
        
        return "\n".join(reasoning_lines)
