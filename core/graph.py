"""Insight-Agent LangGraph StateGraph 构建"""

import json
from typing import Literal

from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
from langgraph.graph import StateGraph, END

from .state import AgentState
from .llm import get_llm
from .tools import tools
from .prompts import get_system_prompt


def create_graph():
    """创建 LangGraph 工作流"""
    # 获取 LLM 并绑定工具
    llm = get_llm()
    llm_with_tools = llm.bind_tools(tools)

    # 创建工具名称到工具的映射
    tool_map = {tool.name: tool for tool in tools}

    def oracle(state: AgentState) -> dict:
        """Oracle 节点：调用 LLM 进行推理"""
        messages = state["messages"]

        # 确保系统消息在最前面
        if not messages or not isinstance(messages[0], SystemMessage):
            system_msg = SystemMessage(content=get_system_prompt())
            messages = [system_msg] + list(messages)

        # 如果有 segment_id，在系统消息后添加上下文提示
        segment_id = state.get("segment_id")
        if segment_id:
            context_msg = SystemMessage(
                content=f"[上下文] 当前会话中已圈选的人群 ID: {segment_id}，用户后续的分析请求应默认使用此人群。"
            )
            # 插入到系统消息之后
            messages = [messages[0], context_msg] + list(messages[1:])

        # 调用 LLM
        response = llm_with_tools.invoke(messages)

        return {"messages": [response]}

    def run_tools(state: AgentState) -> dict:
        """Tools 节点：执行工具调用"""
        messages = state["messages"]
        last_message = messages[-1]

        # 获取工具调用
        tool_calls = last_message.tool_calls

        results = []
        new_segment_id = state.get("segment_id")
        new_dsl = state.get("current_dsl")

        for tool_call in tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]

            # 执行工具
            tool = tool_map.get(tool_name)
            if tool:
                result = tool.invoke(tool_args)

                # 解析结果，提取 segment_id
                try:
                    result_dict = json.loads(result)
                    if "segment_id" in result_dict and tool_name == "create_segment":
                        new_segment_id = result_dict["segment_id"]
                    if "dsl" in result_dict:
                        new_dsl = result_dict["dsl"]
                except json.JSONDecodeError:
                    pass

                results.append(
                    ToolMessage(content=result, tool_call_id=tool_call["id"])
                )
            else:
                results.append(
                    ToolMessage(
                        content=f"工具 {tool_name} 未找到",
                        tool_call_id=tool_call["id"],
                    )
                )

        return {
            "messages": results,
            "segment_id": new_segment_id,
            "current_dsl": new_dsl,
        }

    def should_continue(state: AgentState) -> Literal["tools", "end"]:
        """判断是否需要继续执行工具"""
        messages = state["messages"]
        last_message = messages[-1]

        # 如果最后一条消息有工具调用，继续执行工具
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"

        return "end"

    # 构建 StateGraph
    workflow = StateGraph(AgentState)

    # 添加节点
    workflow.add_node("oracle", oracle)
    workflow.add_node("tools", run_tools)

    # 设置入口点
    workflow.set_entry_point("oracle")

    # 添加条件边
    workflow.add_conditional_edges(
        "oracle",
        should_continue,
        {
            "tools": "tools",
            "end": END,
        },
    )

    # 工具执行后回到 oracle
    workflow.add_edge("tools", "oracle")

    # 编译图
    graph = workflow.compile()

    return graph


def run_agent(user_input: str, state: AgentState | None = None) -> tuple[str, AgentState]:
    """
    运行 Agent

    Args:
        user_input: 用户输入
        state: 可选的现有状态（用于多轮对话）

    Returns:
        (回复内容, 更新后的状态)
    """
    graph = create_graph()

    # 初始化或更新状态
    if state is None:
        state = {
            "messages": [],
            "segment_id": None,
            "current_dsl": None,
        }

    # 添加用户消息
    state["messages"] = list(state["messages"]) + [HumanMessage(content=user_input)]

    # 运行图
    result = graph.invoke(state)

    # 获取最后的 AI 回复
    last_ai_message = None
    for msg in reversed(result["messages"]):
        if isinstance(msg, AIMessage) and msg.content:
            last_ai_message = msg.content
            break

    return last_ai_message or "抱歉，我无法处理您的请求。", result


if __name__ == "__main__":
    # 测试运行
    print("=== Insight-Agent 测试 ===\n")

    # 测试 1：用户圈选
    response, state = run_agent("找出北京地区，年龄在25到35岁之间的女性用户")
    print(f"用户：找出北京地区，年龄在25到35岁之间的女性用户")
    print(f"Agent：{response}\n")
    print(f"当前 segment_id: {state.get('segment_id')}\n")

    # 测试 2：多轮对话 - 分析指标
    response, state = run_agent("分析这群人的购买力", state)
    print(f"用户：分析这群人的购买力")
    print(f"Agent：{response}\n")
