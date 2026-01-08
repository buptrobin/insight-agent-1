# 任务书：基于 LangGraph & 火山引擎的营销分析 Agent (MVP)

## 1. 项目背景

我们需要在 2 天内交付一个名为 "Insight-Agent" 的 Agent 演示版。该 Agent 能够通过自然语言进行用户圈选（生成 DSL）、执行营销行为分析（如转化率、ROI），并支持知识库（RAG）查询。

## 2. 技术栈要求

* **LLM**: 火山引擎 (方舟平台)，使用 `langchain-openai` 适配器。
* `base_url`: `https://ark.cn-beijing.volces.com/api/v3`
* 环境变量: `VOLC_API_KEY`, `ENDPOINT_ID` (即推理接入点 ID)


* **编排层**: LangGraph (手动定义 StateGraph)
* **接口层**: FastAPI
* **前端**: Streamlit
* **状态管理**: 必须在 LangGraph `State` 中维护 `segment_id`，支持多轮对话上下文。

## 3. 核心组件设计

### 3.1 状态定义 (State)

```python
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    segment_id: Optional[str]   # 存储圈选产生的人群ID
    current_dsl: Optional[dict] # 存储生成的DSL，用于展示

```

### 3.2 营销 DSL 定义

DSL 采用 JSON 格式，至少包含：

* `logic`: "and" | "or"
* `conditions`: 列表，包含 `field` (如 city), `op` (如 ==, >), `value`, 以及 `event` (如 sms_sent) 相关过滤。

### 3.3 工具箱 (Tools)

1. **`create_segment_tool`**: 接收 DSL，返回一个 Mock 的 `segment_id` (如 `seg_2026_001`)。
2. **`analyze_metrics_tool`**: 接收 `segment_id` 和指标类型（转化率/ROI/金额），返回 Mock 的统计数字。
3. **`knowledge_base_tool`**: 模拟 RAG 查询，返回关于指标定义或营销规范的文字描述。

---

## 4. 自动化评测集 (Evaluation Suite)

请将以下 10 个用例写入 `tests/cases.json`，并编写 `tests/eval.py` 进行自动化批量测试，计算通过率。

| 编号 | 用户输入 (Query) | 预期工具 | 核心核查点 |
| --- | --- | --- | --- |
| 01 | 找出北京地区，年龄在25到35岁之间的女性用户 | `create_segment` | DSL 包含 city=Beijing, gender=F |
| 02 | 圈选过去7天收到过“年货节”短信但没点击的用户 | `create_segment` | DSL 包含 sms_sent 且 click=0 |
| 03 | 分析人群 seg_123 的短信点击率是多少？ | `analyze_metrics` | 识别 segment_id='seg_123' |
| 04 | 看看这批北京用户从收到短信到下单的转化漏斗 | `analyze_metrics` | 步骤识别为 sms_sent -> order_placed |
| 05 | 计算一下这波“双11活动”的整体 ROI | `analyze_metrics` | 指标识别为 ROI |
| 06 | 什么是归因分析？我们的系统支持哪种模型？ | `knowledge_base` | 识别为咨询意图 |
| 07 | 上海或杭州地区，且消费金额大于1000的客户 | `create_segment` | DSL 包含逻辑 OR(城市) 和 AND(金额) |
| 08 | 针对流失风险高的用户，有哪些推荐营销话术？ | `knowledge_base` | 匹配知识库策略建议 |
| 09 | (接在圈人后) 分析这群人的购买力 | `analyze_metrics` | **需从 State 中自动提取 segment_id** |
| 10 | 帮我查一下昨天的天气 | 直接回复 | 礼貌拒绝或说明超出业务范围 |

---

## 5. 实施路线图 (请逐步执行)

### 第一阶段：基础设施 (2小时)

1. 初始化项目，配置 `ChatOpenAI` 适配器连接火山引擎。
2. 编写 `core/schema.py` 和 `core/state.py`。

### 第二阶段：LangGraph 逻辑 (6小时)

1. 在 `core/tools.py` 中实现 Mock 接口（带详细 docstrings）。
2. 在 `core/graph.py` 中构建 `StateGraph`。
* 实现 `oracle` 节点（调用模型）和 `tools` 节点（执行工具）。
* 设置逻辑：如果模型进行工具调用，执行工具并循环回 `oracle`；否则结束。



### 第三阶段：评测系统 (4小时)

1. 编写 `tests/eval.py`，遍历 10 个用例。
2. **通过率要求**: 只有当工具选择正确且关键参数提取完整时，记为 Pass。
3. 运行评测并输出 ASCII 表格报告。

### 第四阶段：前端展示 (4小时)

1. 使用 **Streamlit** 编写 `app_ui.py`。
2. 侧边栏展示当前 `segment_id` 和生成的 `DSL` 原型。
3. 主界面展示对话流。

---

## 6. 特别注意

* **不要过度设计**: 2 天内优先保证这 10 个用例的通过率。
* **DSL 提示词**: 在 System Prompt 中提供 2-3 个 DSL 生成的 Few-shot 示例，确保生成的 JSON 格式 100% 正确。
* **Mock 逻辑**: `analyze_metrics_tool` 返回的数据最好带点随机性或根据 ID 不同而变化，让演示看起来更真实。

**现在，请开始执行“第一阶段：环境初始化与火山引擎连通性测试”。**

---

### 给用户的建议：

在 Claude Code 开始后，你可以每隔 3-4 个小时问它：**“目前的自动化测试通过率是多少了？有哪些 Case 还没过？”**。这会像“监工”一样逼着它去优化 Prompt 和工具调用的逻辑。

祝你的项目顺利通过领导验收！如果有任何技术细节需要微调，随时回来找我。


  ---
  Ask-CDP Agent 开发计划

  项目概述

  基于 LangGraph 和火山引擎的营销分析 Agent MVP，实现用户圈选、营销分析、知识库查询功能。

  ---
  阶段一：基础设施搭建（预计 2 小时）

  | 序号 | 任务                                                            | 产出文件       |
  |------|-----------------------------------------------------------------|----------------|
  | 1.1  | 配置项目依赖（langchain-openai, langgraph, fastapi, streamlit） | pyproject.toml |
  | 1.2  | 配置火山引擎 LLM 适配器，验证连通性                             | core/llm.py    |
  | 1.3  | 定义 DSL Schema（Pydantic 模型）                                | core/schema.py |
  | 1.4  | 定义 AgentState（messages, segment_id, current_dsl）            | core/state.py  |

  阶段二：LangGraph 核心逻辑（预计 6 小时）

  | 序号 | 任务                                              | 产出文件        |
  |------|---------------------------------------------------|-----------------|
  | 2.1  | 实现 create_segment_tool（DSL → Mock segment_id） | core/tools.py   |
  | 2.2  | 实现 analyze_metrics_tool（转化率/ROI/金额分析）  | core/tools.py   |
  | 2.3  | 实现 knowledge_base_tool（RAG 模拟查询）          | core/tools.py   |
  | 2.4  | 构建 StateGraph（oracle 节点 + tools 节点）       | core/graph.py   |
  | 2.5  | 编写 System Prompt（含 DSL Few-shot 示例）        | core/prompts.py |
  | 2.6  | 实现多轮对话上下文（segment_id 状态传递）         | core/graph.py   |

  阶段三：评测系统（预计 4 小时）

  | 序号 | 任务                                | 产出文件         |
  |------|-------------------------------------|------------------|
  | 3.1  | 编写 10 个测试用例 JSON             | tests/cases.json |
  | 3.2  | 实现自动化评测脚本                  | tests/eval.py    |
  | 3.3  | 实现通过率计算与 ASCII 表格报告输出 | tests/eval.py    |

  阶段四：前端展示（预计 4 小时）

  | 序号 | 任务                                   | 产出文件  |
  |------|----------------------------------------|-----------|
  | 4.1  | Streamlit 主界面（对话流展示）         | app_ui.py |
  | 4.2  | 侧边栏（segment_id、DSL 展示）         | app_ui.py |
  | 4.3  | FastAPI 后端接口（可选，用于生产部署） | api.py    |

  目录结构规划

  insight-agent-1/
  ├── core/
  │   ├── __init__.py
  │   ├── llm.py          # 火山引擎 LLM 配置
  │   ├── schema.py       # DSL Pydantic 模型
  │   ├── state.py        # AgentState 定义
  │   ├── tools.py        # 三个 Mock 工具
  │   ├── prompts.py      # System Prompt + Few-shot
  │   └── graph.py        # LangGraph StateGraph
  ├── tests/
  │   ├── cases.json      # 10 个评测用例
  │   └── eval.py         # 自动化评测脚本
  ├── app_ui.py           # Streamlit 前端
  ├── api.py              # FastAPI 接口（可选）
  ├── main.py             # 入口
  └── pyproject.toml

  ---
  这份计划是基于 design.md 中的 4 个实施阶段转化而来，为开发团队提供了清晰的里程碑和可交付物定义。所有计划已按此完成实施。