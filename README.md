  所有阶段任务已完成，项目结构如下：

  insight-agent-1/
  ├── core/
  │   ├── __init__.py      # 模块导出
  │   ├── llm.py           # 火山引擎 LLM 配置
  │   ├── schema.py        # DSL Pydantic 模型
  │   ├── state.py         # AgentState 定义
  │   ├── tools.py         # 3 个 Mock 工具
  │   ├── prompts.py       # System Prompt + Few-shot
  │   └── graph.py         # LangGraph StateGraph
  ├── tests/
  │   ├── __init__.py
  │   ├── cases.json       # 10 个评测用例
  │   └── eval.py          # 自动化评测脚本
  ├── app_ui.py            # Streamlit 前端
  ├── main.py              # CLI 入口
  └── pyproject.toml       # 依赖配置

  运行方式

  # 交互式命令行
  uv run python main.py

  # 单次查询
  uv run python main.py "找出北京地区的女性用户"

  # Streamlit 前端
  uv run streamlit run app_ui.py

  # 运行评测
  uv run python tests/eval.py

  已测试功能

  | 功能                              | 状态 |
  |-----------------------------------|------|
  | LLM 连通性                        | ✓    |
  | 用户圈选（create_segment）        | ✓    |
  | 指标分析（analyze_metrics）       | ✓    |
  | 知识查询（knowledge_base）        | ✓    |
  | 多轮对话上下文（segment_id 传递） | ✓    |

  建议下一步运行 uv run python tests/eval.py 查看 10 个用例的通过率。