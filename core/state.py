"""LangGraph 状态定义"""

from typing import Annotated, Optional
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """Agent 状态，用于多轮对话上下文管理"""

    # 对话消息列表，使用 add_messages reducer 自动追加
    messages: Annotated[list, add_messages]

    # 当前圈选产生的人群 ID，支持多轮对话中自动引用
    segment_id: Optional[str]

    # 当前生成的 DSL，用于前端展示
    current_dsl: Optional[dict]
