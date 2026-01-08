"""Insight-Agent 入口文件"""

import sys
from core.graph import run_agent


def interactive_mode():
    """交互式命令行模式"""
    print("=" * 60)
    print(" Insight-Agent 营销分析助手")
    print(" 输入 'quit' 或 'exit' 退出")
    print(" 输入 'clear' 清除会话上下文")
    print("=" * 60)
    print()

    state = None

    while True:
        try:
            user_input = input("您: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ["quit", "exit"]:
                print("\n再见！")
                break

            if user_input.lower() == "clear":
                state = None
                print("[会话已清除]\n")
                continue

            response, state = run_agent(user_input, state)

            print(f"\nAgent: {response}")

            if state.get("segment_id"):
                print(f"[当前人群 ID: {state['segment_id']}]")

            print()

        except KeyboardInterrupt:
            print("\n\n再见！")
            break
        except Exception as e:
            print(f"\n错误: {e}\n")


def main():
    """主函数"""
    if len(sys.argv) > 1:
        # 单次查询模式
        query = " ".join(sys.argv[1:])
        response, _ = run_agent(query)
        print(response)
    else:
        # 交互式模式
        interactive_mode()


if __name__ == "__main__":
    main()
