"""火山引擎 LLM 配置模块"""

import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()


def get_llm() -> ChatOpenAI:
    """获取配置好的火山引擎 LLM 实例"""
    return ChatOpenAI(
        api_key=os.getenv("ARK_API_KEY"),
        base_url=os.getenv("ARK_BASE_URL"),
        model=os.getenv("ARK_MODEL", "doubao-seed-1-6-251015"),
        temperature=0.1,
    )


if __name__ == "__main__":
    # 连通性测试
    llm = get_llm()
    response = llm.invoke("你好，请用一句话介绍自己。")
    print(f"LLM 连通性测试成功！\n响应: {response.content}")
