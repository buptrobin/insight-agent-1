"""自动化评测脚本"""

import json
import sys
import time
from pathlib import Path

# 添加项目根目录到 path
sys.path.insert(0, str(Path(__file__).parent.parent))

from langchain_core.messages import AIMessage
from core.graph import create_graph, run_agent


def load_test_cases() -> list[dict]:
    """加载测试用例"""
    cases_path = Path(__file__).parent / "cases.json"
    with open(cases_path, "r", encoding="utf-8") as f:
        return json.load(f)


def check_tool_call(messages: list, expected_tool: str) -> tuple[bool, str]:
    """检查是否调用了预期的工具"""
    tool_calls = []

    for msg in messages:
        if isinstance(msg, AIMessage) and hasattr(msg, "tool_calls") and msg.tool_calls:
            for tc in msg.tool_calls:
                tool_calls.append(tc["name"])

    if expected_tool == "none":
        # 预期不调用任何工具
        if not tool_calls:
            return True, "正确：未调用工具"
        return False, f"错误：预期不调用工具，实际调用了 {tool_calls}"

    if expected_tool in tool_calls:
        return True, f"正确：调用了 {expected_tool}"

    return False, f"错误：预期调用 {expected_tool}，实际调用了 {tool_calls or '无'}"


def check_response_content(response: str, check_points: list[str]) -> tuple[bool, list[str]]:
    """检查响应内容是否包含关键点"""
    matched = []
    missed = []

    response_lower = response.lower()
    for point in check_points:
        if point.lower() in response_lower:
            matched.append(point)
        else:
            missed.append(point)

    # 至少匹配一半的检查点算通过
    success = len(matched) >= len(check_points) / 2

    return success, missed


def run_single_test(case: dict, state: dict | None = None) -> dict:
    """运行单个测试用例"""
    query = case["query"]
    expected_tool = case["expected_tool"]
    check_points = case.get("check_points", [])

    start_time = time.time()

    try:
        response, result_state = run_agent(query, state)
        elapsed = time.time() - start_time

        # 检查工具调用
        tool_ok, tool_msg = check_tool_call(result_state["messages"], expected_tool)

        # 检查响应内容
        content_ok, missed_points = check_response_content(response, check_points)

        # 综合判断
        passed = tool_ok and content_ok

        return {
            "case_id": case["id"],
            "description": case["description"],
            "query": query,
            "passed": passed,
            "tool_check": {"passed": tool_ok, "message": tool_msg},
            "content_check": {
                "passed": content_ok,
                "missed_points": missed_points,
            },
            "response": response[:200] + "..." if len(response) > 200 else response,
            "elapsed": round(elapsed, 2),
            "state": result_state,
        }

    except Exception as e:
        return {
            "case_id": case["id"],
            "description": case["description"],
            "query": query,
            "passed": False,
            "error": str(e),
            "elapsed": round(time.time() - start_time, 2),
            "state": None,
        }


def print_ascii_table(results: list[dict]) -> None:
    """打印 ASCII 表格报告"""
    print("\n" + "=" * 80)
    print(" Insight-Agent 自动化评测报告")
    print("=" * 80)

    # 表头
    header = f"{'ID':<4} {'描述':<30} {'结果':<8} {'耗时':<8} {'工具检查':<15}"
    print(header)
    print("-" * 80)

    passed_count = 0
    total_time = 0

    for r in results:
        status = "✓ PASS" if r["passed"] else "✗ FAIL"
        elapsed = f"{r['elapsed']}s"
        tool_status = r.get("tool_check", {}).get("passed", False)
        tool_icon = "✓" if tool_status else "✗"

        # 截断描述
        desc = r["description"][:28] + ".." if len(r["description"]) > 30 else r["description"]

        print(f"{r['case_id']:<4} {desc:<30} {status:<8} {elapsed:<8} {tool_icon}")

        if r["passed"]:
            passed_count += 1
        total_time += r["elapsed"]

    print("-" * 80)

    # 统计
    pass_rate = (passed_count / len(results)) * 100 if results else 0
    print(f"\n总计: {len(results)} 个用例")
    print(f"通过: {passed_count} 个 ({pass_rate:.1f}%)")
    print(f"失败: {len(results) - passed_count} 个")
    print(f"总耗时: {total_time:.2f}s")
    print("=" * 80)

    # 显示失败用例详情
    failed = [r for r in results if not r["passed"]]
    if failed:
        print("\n失败用例详情:")
        print("-" * 80)
        for r in failed:
            print(f"\n[{r['case_id']}] {r['description']}")
            print(f"  查询: {r['query']}")
            if "error" in r:
                print(f"  错误: {r['error']}")
            else:
                print(f"  工具检查: {r['tool_check']['message']}")
                if r["content_check"]["missed_points"]:
                    print(f"  缺失检查点: {r['content_check']['missed_points']}")
                print(f"  响应: {r['response'][:100]}...")


def run_evaluation() -> list[dict]:
    """运行完整评测"""
    cases = load_test_cases()
    results = []

    print("\n开始评测...")
    print(f"共 {len(cases)} 个测试用例\n")

    context_state = None

    for i, case in enumerate(cases):
        print(f"[{i+1}/{len(cases)}] 测试 {case['id']}: {case['description'][:30]}...", end=" ", flush=True)

        # 处理需要上下文的用例
        if case.get("requires_context") and case.get("context_query"):
            # 先执行上下文查询
            _, context_state = run_agent(case["context_query"])

        state = context_state if case.get("requires_context") else None
        result = run_single_test(case, state)
        results.append(result)

        status = "✓" if result["passed"] else "✗"
        print(f"{status} ({result['elapsed']}s)")

    return results


def main():
    """主函数"""
    results = run_evaluation()
    print_ascii_table(results)

    # 保存详细报告
    report_path = Path(__file__).parent / "eval_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        # 移除不可序列化的 state
        serializable_results = []
        for r in results:
            r_copy = {k: v for k, v in r.items() if k != "state"}
            serializable_results.append(r_copy)
        json.dump(serializable_results, f, ensure_ascii=False, indent=2)

    print(f"\n详细报告已保存至: {report_path}")

    # 返回退出码
    passed = sum(1 for r in results if r["passed"])
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
