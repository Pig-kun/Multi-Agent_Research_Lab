# Multi-Agent Research Lab

> 多智能体自主研究系统 — 多个 AI Agent 协作进行深度研究，产出结构化研究报告。

## 概述

传统 AI 问答是一问一答。Multi-Agent Research Lab 模拟一个**研究团队**的工作方式：多个智能体各司其职，通过多轮协作产出高质量的研究报告。

### Agent 角色

| 角色 | 职责 |
|---|---|
| **Researcher** 研究员 | 搜集信息，多维度并行调研 |
| **Analyst** 分析师 | 识别模式、趋势，提炼洞见 |
| **Critic** 评审员 | 挑战假设、发现漏洞、提出质疑 |
| **Synthesizer** 撰稿人 | 整合所有成果，撰写最终报告 |

### 工作流程

```
用户输入主题
    │
    ▼
[Orchestrator] 拆分研究维度
    │
    ├──▶ [Researcher #1] 维度一调研
    ├──▶ [Researcher #2] 维度二调研  ← 并行执行
    ├──▶ [Researcher #3] 维度三调研
    │
    ▼
[Analyst] 整合分析，发现趋势
    │
    ▼
[Critic] 挑战分析，指出漏洞
    │
    ▼
[Synthesizer] 撰写报告初稿
    │
    ▼
[Critic] 审阅初稿，提出修改意见
    │
    ▼
[Synthesizer] 定稿输出
```

## 快速开始

### 环境要求

- Python 3.11+
- OpenAI-compatible API（OpenAI / DeepSeek / Kimi / 小米 等）

### 安装

```bash
git clone https://github.com/Pig-kun/Multi-Agent_Research_Lab.git
cd Multi-Agent_Research_Lab
pip install -r requirements.txt
```

### 配置

```bash
cp .env.example .env
# 编辑 .env，填入 API 信息
```

### 运行

```bash
# 研究任意主题
python -m src.main --topic "量子计算在金融领域的应用前景"

# 运行演示
python -m src.main --demo
```

## 项目结构

```
src/
├── main.py            # CLI 入口
├── config.py          # 配置管理
├── orchestrator.py    # Agent 编排器
├── llm/
│   └── client.py      # LLM API 客户端
├── agents/
│   ├── base.py        # Agent 基类
│   ├── researcher.py  # 研究员
│   ├── analyst.py     # 分析师
│   ├── critic.py      # 评审员
│   └── synthesizer.py # 撰稿人
└── tools/
    └── search.py      # 搜索工具
```

## Token 用量

本系统的 token 消耗源于多 Agent 多轮协作，单次完整研究任务的预期消耗：

- 基础研究：~15K-30K tokens
- 深度研究（含搜索）：~50K-100K tokens
- 大批量研究（多个主题并行）：~500K+ tokens

这正是申请大规模 token 额度的原因 — 多 Agent 协作让 LLM 产出质量质的飞跃，但 token 消耗也成倍增长。

## License

MIT
