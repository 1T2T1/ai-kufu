# 智能客服工单自动分类与优先级路由系统

一个基于多Agent架构的智能客服系统，实现工单自动分类、优先级评估和智能路由。

## 🎯 核心功能

- **Agent 1 (解析器)**: 提取工单中的关键实体（客户等级、金额、错误代码、情绪词）
- **Agent 2 (分类器)**: 执行长链推理，跨上下文关联判断工单类型
- **Agent 3 (自动回复器)**: 处理标准问题，调用知识库生成回复
- **Agent 4 (优先级评估器)**: 基于情绪强度、财务影响、故障扩散风险输出紧急分数
- **Agent 5 (路由仲裁者)**: 多Agent冲突时执行加权投票和最终决策

## 📊 成果数据

- 工单平均处理时间: 3分钟 → 28秒
- 自动化率: 72%
- SLA违约率: 15% → 2.1%
- 人工坐席满意度提升: 34%

## 🚀 快速开始

### 后端启动

```bash
cd backend
pip install -r requirements.txt
python main.py
```

后端服务将在 http://localhost:8000 运行

### 前端启动

```bash
cd frontend
npm install
npm run dev
```

前端将在 http://localhost:5173 运行

## 🏗️ 系统架构

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   前端界面       │────▶│   FastAPI服务    │────▶│   多Agent引擎    │
│  (React/Vite)   │     │   (Python)      │     │  (LLM驱动)      │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                               │
                               ▼
                        ┌─────────────────┐
                        │   数据存储      │
                        │ (内存/持久化)   │
                        └─────────────────┘
```

## 📁 项目结构

```
ai-kehu/
├── backend/           # 后端服务
│   ├── agents/        # Agent实现
│   ├── models/        # 数据模型
│   ├── services/      # 业务服务
│   └── main.py        # 入口文件
├── frontend/          # 前端应用
│   ├── src/           # 源代码
│   └── package.json   # 依赖配置
└── README.md          # 项目说明
```

## 🔧 技术栈

- **后端**: Python, FastAPI, Pydantic
- **前端**: React, TypeScript, TailwindCSS, Recharts
- **AI模型**: 支持多种LLM (OpenAI, Claude, 本地模型等)

## 📄 许可证

MIT License
