"""营销 DSL Schema 定义"""

from typing import Literal, Optional
from pydantic import BaseModel, Field


class DSLCondition(BaseModel):
    """DSL 条件定义"""

    field: str = Field(..., description="字段名，如 city, age, gender, amount")
    op: Literal["==", "!=", ">", "<", ">=", "<=", "in", "not_in", "between"] = Field(
        ..., description="操作符"
    )
    value: str | int | float | list = Field(..., description="比较值")
    # 事件相关字段
    event: Optional[str] = Field(None, description="事件名，如 sms_sent, click, order_placed")
    event_filter: Optional[dict] = Field(None, description="事件过滤条件")


class MarketingDSL(BaseModel):
    """营销圈选 DSL"""

    logic: Literal["and", "or"] = Field(default="and", description="条件逻辑关系")
    conditions: list[DSLCondition] = Field(default_factory=list, description="条件列表")
    time_range: Optional[dict] = Field(None, description="时间范围，如 {\"days\": 7}")
    campaign: Optional[str] = Field(None, description="营销活动名称")


class SegmentResult(BaseModel):
    """圈选结果"""

    segment_id: str = Field(..., description="人群 ID")
    dsl: MarketingDSL = Field(..., description="生成的 DSL")
    estimated_count: int = Field(default=0, description="预估人数")


class MetricsResult(BaseModel):
    """分析指标结果"""

    segment_id: str = Field(..., description="人群 ID")
    metric_type: str = Field(..., description="指标类型")
    value: float = Field(..., description="指标值")
    details: Optional[dict] = Field(None, description="详细数据")


class KnowledgeResult(BaseModel):
    """知识库查询结果"""

    query: str = Field(..., description="查询问题")
    answer: str = Field(..., description="回答内容")
    sources: list[str] = Field(default_factory=list, description="来源")
