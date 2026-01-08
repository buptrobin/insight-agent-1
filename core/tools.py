"""Insight-Agent 工具定义"""

import random
import json
from datetime import datetime
from typing import Optional
from langchain_core.tools import tool

from .schema import MarketingDSL


@tool
def create_segment(dsl_json: str) -> str:
    """
    根据营销 DSL 创建用户人群圈选。

    Args:
        dsl_json: JSON 格式的 DSL 字符串，包含：
            - logic: "and" 或 "or"，条件之间的逻辑关系
            - conditions: 条件列表，每个条件包含 field, op, value
            - time_range: 可选，时间范围如 {"days": 7}
            - campaign: 可选，营销活动名称

    Returns:
        包含 segment_id 和预估人数的 JSON 字符串

    示例输入:
        {"logic": "and", "conditions": [{"field": "city", "op": "==", "value": "Beijing"}]}
    """
    try:
        dsl_dict = json.loads(dsl_json)
        dsl = MarketingDSL(**dsl_dict)
    except (json.JSONDecodeError, Exception) as e:
        return json.dumps({"error": f"DSL 解析失败: {str(e)}"}, ensure_ascii=False)

    # 生成 Mock segment_id
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    segment_id = f"seg_{timestamp}_{random.randint(100, 999)}"

    # 模拟预估人数（根据条件数量和逻辑类型变化）
    base_count = random.randint(10000, 100000)
    if dsl.logic == "and":
        estimated_count = base_count // (len(dsl.conditions) + 1)
    else:
        estimated_count = base_count * len(dsl.conditions) // 2

    result = {
        "segment_id": segment_id,
        "estimated_count": estimated_count,
        "dsl": dsl.model_dump(),
        "status": "created",
        "message": f"人群圈选成功，预估覆盖 {estimated_count:,} 人",
    }
    return json.dumps(result, ensure_ascii=False)


@tool
def analyze_metrics(segment_id: str, metric_type: str, campaign: Optional[str] = None) -> str:
    """
    分析指定人群的营销指标。

    Args:
        segment_id: 人群 ID，如 "seg_2026_001"
        metric_type: 指标类型，支持：
            - "conversion_rate": 转化率
            - "click_rate": 点击率
            - "roi": 投资回报率
            - "revenue": 收入金额
            - "funnel": 转化漏斗
            - "purchase_power": 购买力分析
        campaign: 可选，营销活动名称

    Returns:
        包含指标数据的 JSON 字符串
    """
    # 根据 segment_id 生成稳定但有变化的随机数
    seed = hash(segment_id) % 10000
    random.seed(seed)

    metrics_data = {
        "conversion_rate": {
            "value": round(random.uniform(2.5, 15.8), 2),
            "unit": "%",
            "benchmark": 5.0,
            "trend": random.choice(["up", "down", "stable"]),
            "details": {
                "impressions": random.randint(50000, 200000),
                "clicks": random.randint(2000, 10000),
                "conversions": random.randint(100, 2000),
            },
        },
        "click_rate": {
            "value": round(random.uniform(1.2, 8.5), 2),
            "unit": "%",
            "benchmark": 3.0,
            "details": {
                "total_sent": random.randint(10000, 50000),
                "delivered": random.randint(9000, 48000),
                "clicked": random.randint(500, 5000),
            },
        },
        "roi": {
            "value": round(random.uniform(1.5, 8.0), 2),
            "unit": "x",
            "benchmark": 3.0,
            "details": {
                "cost": random.randint(10000, 100000),
                "revenue": random.randint(30000, 500000),
            },
        },
        "revenue": {
            "value": random.randint(100000, 2000000),
            "unit": "CNY",
            "details": {
                "orders": random.randint(500, 5000),
                "avg_order_value": random.randint(100, 500),
            },
        },
        "funnel": {
            "value": None,
            "unit": "funnel",
            "steps": [
                {"name": "短信发送", "count": random.randint(50000, 100000), "rate": 100.0},
                {
                    "name": "短信送达",
                    "count": random.randint(45000, 95000),
                    "rate": round(random.uniform(90, 98), 1),
                },
                {
                    "name": "短信点击",
                    "count": random.randint(2000, 10000),
                    "rate": round(random.uniform(3, 12), 1),
                },
                {
                    "name": "页面浏览",
                    "count": random.randint(1500, 8000),
                    "rate": round(random.uniform(2, 10), 1),
                },
                {
                    "name": "下单转化",
                    "count": random.randint(200, 2000),
                    "rate": round(random.uniform(0.5, 3), 1),
                },
            ],
        },
        "purchase_power": {
            "value": random.choice(["高", "中高", "中", "中低", "低"]),
            "unit": "level",
            "details": {
                "avg_spending": random.randint(500, 5000),
                "frequency": round(random.uniform(1.5, 8.0), 1),
                "recency_days": random.randint(7, 90),
                "segments": {
                    "high_value": f"{random.randint(10, 30)}%",
                    "medium_value": f"{random.randint(30, 50)}%",
                    "low_value": f"{random.randint(20, 40)}%",
                },
            },
        },
    }

    # 重置随机种子
    random.seed()

    metric_key = metric_type.lower().replace(" ", "_").replace("-", "_")

    # 尝试匹配指标类型
    matched_metric = None
    for key in metrics_data:
        if key in metric_key or metric_key in key:
            matched_metric = key
            break

    if not matched_metric:
        # 默认返回转化率
        matched_metric = "conversion_rate"

    data = metrics_data[matched_metric]

    result = {
        "segment_id": segment_id,
        "metric_type": matched_metric,
        "campaign": campaign,
        **data,
        "generated_at": datetime.now().isoformat(),
    }

    return json.dumps(result, ensure_ascii=False)


@tool
def knowledge_base(query: str) -> str:
    """
    查询营销知识库，获取指标定义、营销规范或策略建议。

    Args:
        query: 查询问题，如 "什么是归因分析？" 或 "流失用户营销话术"

    Returns:
        知识库回答的 JSON 字符串
    """
    # 模拟知识库内容
    knowledge_entries = {
        "归因分析": {
            "answer": """归因分析（Attribution Analysis）是一种用于确定哪些营销触点对转化贡献最大的分析方法。

我们系统支持以下归因模型：
1. **首次触点归因**：将转化完全归因于用户的第一次接触点
2. **末次触点归因**：将转化完全归因于转化前的最后一个触点
3. **线性归因**：将转化平均分配给所有触点
4. **时间衰减归因**：越接近转化的触点获得越高权重

建议：对于短期营销活动，推荐使用末次触点归因；对于品牌建设类活动，推荐使用线性归因。""",
            "sources": ["营销分析手册 v2.0", "归因模型白皮书"],
        },
        "转化率": {
            "answer": """转化率（Conversion Rate）是衡量营销效果的核心指标。

计算公式：转化率 = (转化次数 / 触达人数) × 100%

行业基准：
- 短信营销：2-5%
- 电子邮件：1-3%
- Push 推送：3-8%
- 站内消息：5-15%

影响因素：
1. 目标人群精准度
2. 内容相关性
3. 发送时机
4. 落地页体验""",
            "sources": ["营销指标定义文档", "行业基准报告 2024"],
        },
        "roi": {
            "answer": """ROI（Return on Investment）即投资回报率，是衡量营销活动经济效益的关键指标。

计算公式：ROI = (营销收入 - 营销成本) / 营销成本

解读标准：
- ROI > 3：优秀，建议加大投入
- ROI 1-3：良好，可持续优化
- ROI < 1：需要重新评估策略

优化建议：
1. 提高人群精准度
2. 优化触达时机
3. A/B 测试创意内容
4. 减少无效触达""",
            "sources": ["ROI 计算指南", "营销效果评估手册"],
        },
        "流失": {
            "answer": """针对流失风险高的用户，推荐以下营销话术策略：

**挽回类话术**：
1. "好久不见，我们很想念您！专属优惠券已到账，点击领取 →"
2. "您有一份专属礼品待领取，限时 48 小时，点击查看 →"
3. "检测到您的账户有未使用的积分即将过期，立即兑换 →"

**激活类话术**：
1. "根据您的偏好，为您精选了这些新品，点击探索 →"
2. "您关注的商品降价了！限时特惠，先到先得 →"

**最佳实践**：
- 发送时间：工作日 10:00-12:00 或 19:00-21:00
- 个性化：使用用户姓名和历史行为数据
- 紧迫感：设置限时优惠，制造稀缺性""",
            "sources": ["用户挽回策略手册", "营销话术库 v3.0"],
        },
        "圈选": {
            "answer": """用户圈选是根据特定条件筛选目标用户群体的过程。

**常用圈选维度**：
1. 人口属性：性别、年龄、城市、职业
2. 行为数据：浏览、点击、购买、收藏
3. 交易数据：消费金额、频次、最近购买时间
4. 营销响应：短信点击、邮件打开、Push 点击

**RFM 模型**：
- R（Recency）：最近一次购买时间
- F（Frequency）：购买频率
- M（Monetary）：消费金额

**圈选建议**：
1. 避免条件过于宽泛导致人群过大
2. 避免条件过于严格导致人群过小
3. 建议人群规模在 1万-50万 之间""",
            "sources": ["用户圈选指南", "CDP 使用手册"],
        },
    }

    # 匹配知识条目
    matched_entry = None
    query_lower = query.lower()

    for key, entry in knowledge_entries.items():
        if key.lower() in query_lower or any(
            keyword in query_lower for keyword in [key.lower(), key.replace("_", "")]
        ):
            matched_entry = entry
            break

    if not matched_entry:
        # 默认回答
        matched_entry = {
            "answer": f"关于「{query}」的问题，我在知识库中没有找到直接匹配的内容。建议您：\n1. 尝试使用更具体的关键词\n2. 咨询您的客户成功经理\n3. 查阅平台帮助文档",
            "sources": ["系统默认回复"],
        }

    result = {
        "query": query,
        "answer": matched_entry["answer"],
        "sources": matched_entry["sources"],
        "generated_at": datetime.now().isoformat(),
    }

    return json.dumps(result, ensure_ascii=False)


# 导出工具列表
tools = [create_segment, analyze_metrics, knowledge_base]
