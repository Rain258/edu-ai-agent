# 🎓 少儿编程教育AI Agent

> 大模型应用开发学习项目 | 8周实战训练营

## 📋 项目简介

基于LangGraph + RAG + 多智能体协作的少儿编程教育AI系统，包含：
- 🤖 多模型统一调度（通义千问/DeepSeek/智谱）
- 📚 RAG编程教材知识库问答
- 🧠 ReAct智能体代码调试助手
- 👥 多角色协同教学智能体

## 🛠️ 技术栈

- **后端**: Python 3.10+, FastAPI, LangGraph
- **前端**: Vue3, TypeScript
- **向量库**: Chroma(开发) / Milvus(生产)
- **部署**: Docker, Docker Compose

## 🚀 快速开始

```bash
# 1. 克隆项目
git clone https://github.com/YOUR_USERNAME/edu-ai-agent.git
cd edu-ai-agent

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env 填入你的API Key

# 3. 运行验证
python check_env.py
```

## 📁 项目结构

```
edu-ai-agent/
├── backend/          # 后端代码
│   ├── api/          # API路由
│   ├── core/         # 核心逻辑
│   ├── models/       # 数据模型
│   ├── utils/        # 工具函数
│   └── prompts/      # Prompt模板
├── frontend/         # 前端代码
│   └── src/
│       ├── components/
│       ├── views/
│       ├── assets/
│       └── utils/
├── docs/             # 学习笔记
├── docker/           # 容器配置
└── tests/            # 测试代码
```

## 📅 开发计划

| 周次 | 内容 | 状态 |
|------|------|------|
| Week 1 | LLM API封装 + FastAPI基础 | 🚧 进行中 |
| Week 2 | 原生手写ReAct Agent | ⏳ 待开始 |
| Week 3-4 | LangGraph核心 | ⏳ 待开始 |
| Week 5 | RAG检索增强 | ⏳ 待开始 |
| Week 6 | 多智能体协作 | ⏳ 待开始 |
| Week 7 | 工程化部署 | ⏳ 待开始 |
| Week 8 | 项目打磨 + 面试准备 | ⏳ 待开始 |

## 📝 License

MIT License
