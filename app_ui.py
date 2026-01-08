"""Insight-Agent Streamlit 前端界面"""

import json
import streamlit as st
from core.graph import run_agent


# 页面配置
st.set_page_config(
    page_title="Insight-Agent - 营销分析助手",
    page_icon="📊",
    layout="wide",
)

# 初始化 session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "agent_state" not in st.session_state:
    st.session_state.agent_state = None
if "segment_id" not in st.session_state:
    st.session_state.segment_id = None
if "current_dsl" not in st.session_state:
    st.session_state.current_dsl = None


def main():
    # 侧边栏
    with st.sidebar:
        st.title("📊 Insight-Agent")
        st.markdown("---")

        # 显示当前上下文
        st.subheader("当前会话上下文")

        if st.session_state.segment_id:
            st.success(f"**人群 ID**: `{st.session_state.segment_id}`")
        else:
            st.info("暂无圈选人群")

        if st.session_state.current_dsl:
            st.subheader("当前 DSL")
            st.json(st.session_state.current_dsl)

        st.markdown("---")

        # 清除会话按钮
        if st.button("🔄 清除会话", use_container_width=True):
            st.session_state.messages = []
            st.session_state.agent_state = None
            st.session_state.segment_id = None
            st.session_state.current_dsl = None
            st.rerun()

        st.markdown("---")

        # 使用说明
        with st.expander("📖 使用说明"):
            st.markdown("""
            **Insight-Agent 可以帮助您：**

            1. **用户圈选**
               - "找出北京地区的女性用户"
               - "圈选过去7天收到过短信的用户"

            2. **指标分析**
               - "分析这群人的转化率"
               - "计算整体 ROI"

            3. **知识查询**
               - "什么是归因分析？"
               - "流失用户营销话术"
            """)

        # 示例查询
        with st.expander("💡 示例查询"):
            examples = [
                "找出北京地区，年龄在25到35岁之间的女性用户",
                "上海或杭州地区，且消费金额大于1000的客户",
                "分析人群 seg_123 的短信点击率",
                "什么是归因分析？",
            ]
            for ex in examples:
                if st.button(ex, key=f"ex_{ex[:20]}", use_container_width=True):
                    st.session_state.pending_input = ex

    # 主界面
    st.title("💬 Insight-Agent 营销分析助手")

    # 显示历史消息
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # 处理待处理的示例输入
    pending_input = st.session_state.get("pending_input")
    if pending_input:
        st.session_state.pending_input = None
        process_input(pending_input)
        st.rerun()

    # 用户输入
    if prompt := st.chat_input("请输入您的问题..."):
        process_input(prompt)
        st.rerun()


def process_input(user_input: str):
    """处理用户输入"""
    # 添加用户消息
    st.session_state.messages.append({"role": "user", "content": user_input})

    # 调用 Agent
    with st.spinner("正在思考..."):
        try:
            response, state = run_agent(user_input, st.session_state.agent_state)

            # 更新状态
            st.session_state.agent_state = state
            if state.get("segment_id"):
                st.session_state.segment_id = state["segment_id"]
            if state.get("current_dsl"):
                st.session_state.current_dsl = state["current_dsl"]

            # 添加 AI 回复
            st.session_state.messages.append({"role": "assistant", "content": response})

        except Exception as e:
            error_msg = f"抱歉，处理请求时发生错误: {str(e)}"
            st.session_state.messages.append({"role": "assistant", "content": error_msg})


if __name__ == "__main__":
    main()
