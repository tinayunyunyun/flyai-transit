"""
flyai-transit — Pydantic v2 数据模型。

两层架构：
  1. Aviationstack 原始响应模型（FlightStatus 等）— 忠实于 API JSON 结构
  2. 业务领域模型（TransitPlan / DelayPlan 等）— 每个事实性结论带 source_type 标注

设计原则：
  - 每个事实性判断模型都直接携带 source_type / source_url / fetched_at 三个扁平字段，
    前端据此渲染 🟢 规则 / 🟡 经验 / ⚪ 未知 徽章。
  - Aviationstack 原始模型全字段 Optional，容忍 API 大量返回 null。
  - Gate 值可以是精确值（"C18"）或范围值（"3-6"），一律存为 Optional[str]。
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Literal, Optional

from pydantic import BaseModel, Field


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 来源标注 — v3.1 数据源分层徽章系统
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class SourceType(str, Enum):
    """数据来源层级，对应卡片上的三种徽章。"""
    RULE = "rule"              # 🟢 官方规则 / API 实时数据 / 白名单事实
    EXPERIENCE = "experience"  # 🟡 真实旅客经验（小红书 curated 等）
    UNKNOWN = "unknown"        # ⚪ 兜底 —— "请以柜台/官方为准"


class SourceInfo(BaseModel):
    """可复用的来源追踪块（工具类，方便批量构造）。"""
    source_type: SourceType = SourceType.UNKNOWN
    source_url: Optional[str] = None
    fetched_at: Optional[datetime] = None


class SourcedModel(BaseModel):
    """所有事实性判断模型的基类。

    每个继承此类的模型都自动携带三个扁平字段：
      - source_type: 来源层级（rule / experience / unknown）
      - source_url: 官方页面 / 原帖链接
      - fetched_at: 数据获取时间
    """
    source_type: SourceType = SourceType.UNKNOWN
    source_url: Optional[str] = None
    fetched_at: Optional[datetime] = None


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Aviationstack 原始模型 — 忠实于 API JSON
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class AviationstackPagination(BaseModel):
    """Aviationstack 分页信息。"""
    limit: int
    offset: int
    count: int
    total: int


class FlightEndpoint(BaseModel):
    """航班出发或到达端信息 — 容忍 API 返回的大量 null。

    已知怪癖：
      - DOH departure.terminal 始终为 null（单航站楼机场没有 terminal 概念）
      - arrival.baggage 覆盖率低（行李传送带号经常缺失）
      - gate 可能是范围字符串如 "3-6"（登机口尚未精确分配）
    """
    airport: Optional[str] = None
    timezone: Optional[str] = None
    iata: Optional[str] = None
    icao: Optional[str] = None
    terminal: Optional[str] = None
    gate: Optional[str] = None
    delay: Optional[int] = None
    scheduled: Optional[datetime] = None
    estimated: Optional[datetime] = None
    actual: Optional[datetime] = None
    estimated_runway: Optional[datetime] = None
    actual_runway: Optional[datetime] = None
    baggage: Optional[str] = None  # 仅到达端有意义


class AirlineInfo(BaseModel):
    """航空公司基本信息。"""
    name: Optional[str] = None
    iata: Optional[str] = None
    icao: Optional[str] = None


class FlightInfo(BaseModel):
    """航班号信息（含代码共享关系）。"""
    number: Optional[str] = None
    iata: Optional[str] = None
    icao: Optional[str] = None
    codeshared: Optional[dict] = None


class AircraftInfo(BaseModel):
    """机型详情 — scheduled 状态下可能全部为 null。"""
    registration: Optional[str] = None
    iata: Optional[str] = None
    icao: Optional[str] = None
    icao24: Optional[str] = None


class LivePosition(BaseModel):
    """航机实时位置（Aviationstack 免费版意外包含此数据）。

    仅当 flight_status == "active" 时存在；落地后为 null。
    可用于 Mode B 延误应急卡的小地图展示。
    """
    updated: Optional[datetime] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    altitude: Optional[float] = None       # 米
    direction: Optional[float] = None      # 方位角（度）
    speed_horizontal: Optional[float] = None  # km/h
    speed_vertical: Optional[float] = None
    is_ground: Optional[bool] = None


class FlightStatus(BaseModel):
    """航班实时状态（反序列化自 Aviationstack /flights 响应的 data 数组元素）。

    必须处理三种状态：
      - scheduled: 大量字段为 null，gate 可能是范围值 "3-6"
      - active: gate 精确 "C18"，delay 有值，live 对象完整（含经纬度/高度/速度）
      - landed: actual 时间齐全，live 为 null，历史延误数据保留
    """
    flight_date: Optional[str] = None
    flight_status: Optional[str] = None  # scheduled | active | landed | cancelled | ...
    departure: FlightEndpoint = Field(default_factory=FlightEndpoint)
    arrival: FlightEndpoint = Field(default_factory=FlightEndpoint)
    airline: AirlineInfo = Field(default_factory=AirlineInfo)
    flight: FlightInfo = Field(default_factory=FlightInfo)
    aircraft: Optional[AircraftInfo] = None
    live: Optional[LivePosition] = None


class AviationstackResponse(BaseModel):
    """Aviationstack API 完整响应（分页信息 + data 数组）。"""
    pagination: AviationstackPagination
    data: list[FlightStatus]


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 业务领域模型 — 每个事实性结论都继承 SourcedModel
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class Airport(SourcedModel):
    """机场信息（含人工 curated 的知识）。"""
    iata: str
    name: str
    name_en: Optional[str] = None
    has_single_terminal: bool = False
    concourses: Optional[list[str]] = None  # DOH: ["A","B","C","D","E"]
    terminal_count: Optional[int] = None
    mct_domestic_minutes: Optional[int] = None
    mct_international_minutes: Optional[int] = None
    baggage_note: Optional[str] = None


class Flight(SourcedModel):
    """解析后的航班（由 FlightStatus 加工而来，附带来源追踪）。"""
    flight_iata: str          # "QR123"
    airline_iata: str         # "QR"
    airline_name: Optional[str] = None
    departure_iata: str
    arrival_iata: str
    departure_terminal: Optional[str] = None
    departure_gate: Optional[str] = None
    arrival_terminal: Optional[str] = None
    arrival_gate: Optional[str] = None
    scheduled_departure: Optional[datetime] = None
    actual_departure: Optional[datetime] = None
    scheduled_arrival: Optional[datetime] = None
    actual_arrival: Optional[datetime] = None
    delay_minutes: Optional[int] = None
    status: Optional[str] = None  # scheduled | active | landed
    aircraft_type: Optional[str] = None
    live: Optional[LivePosition] = None


# --- 枚举 ---

class TimePressure(str, Enum):
    """时间压力分级（基于 MCT 动态计算，无 MCT 时退化为 60/120 保守固定值）。"""
    RELAXED = "relaxed"    # 缓冲 > MCT×2.0（或 > 120 分钟）
    NORMAL = "normal"      # 缓冲 MCT×1.0 ~ MCT×2.0（或 60-120 分钟）
    TIGHT = "tight"        # 缓冲 < MCT×1.0（或 < 60 分钟）


class BaggageVerdict(str, Enum):
    """行李重托运判定结果。"""
    RECHECK_REQUIRED = "recheck_required"
    LIKELY_THROUGH = "likely_through"
    UNKNOWN = "unknown"


class VisaVerdict(str, Enum):
    """签证判定结果。"""
    NOT_REQUIRED = "not_required"
    TWOV_ELIGIBLE = "twov_eligible"  # 过境免签（如 DOH 96 小时）
    REQUIRED = "required"
    UNKNOWN = "unknown"


class DelayVerdict(str, Enum):
    """延误后赶机判定结果。"""
    CAN_MAKE_IT = "can_make_it"
    UNLIKELY = "unlikely"
    IMPOSSIBLE = "impossible"
    CANCELLED = "cancelled"


# --- 决策模型 ---

class BaggageDecision(SourcedModel):
    """行李重托运决策（三级优先判断）。

    优先级（数字越小越优先）：
      1 = 柜台工作人员确认 + 行李小票/回执
      2 = 票务结构 + 第三方接口（航司规则 / IATA Interline 协议）
      3 = 通用经验
    """
    verdict: BaggageVerdict
    reason: str
    judgment_level: Literal[1, 2, 3]
    how_to_confirm: str
    tag_destination: Optional[str] = None
    is_interline: Optional[bool] = None
    is_codeshare: Optional[bool] = None


class VisaCheck(SourcedModel):
    """签证 / 入境检查结果。

    严格规则：签证结论绝不允许来自 LLM 自由发挥。
    只允许白名单事实或明确的 "unknown" 兜底。
    """
    verdict: VisaVerdict
    summary: str
    conditions: Optional[list[str]] = None
    confidence: Literal["high", "medium", "low"] = "low"
    disclaimer: str = "请以航司柜台/机场官方/出入境管理部门为准"


class ImmigrationDecision(SourcedModel):
    """是否需要在中转机场过边检。"""
    required: Optional[bool] = None  # None = 未知
    reason: str


class QueueInfo(SourcedModel):
    """某个关卡的排队 / 客流信息。"""
    checkpoint: str  # "immigration" | "security" | "baggage_claim"
    level: Optional[Literal["low", "medium", "high"]] = None
    wait_minutes: Optional[int] = None
    signal_type: Literal["official", "flightqueue", "proxy", "none"] = "none"
    summary: str


class TransitStep(SourcedModel):
    """转机动线中的单个步骤。"""
    step_number: int
    title: str
    description: str
    estimated_minutes: Optional[int] = None
    follow_signs: Optional[str] = None   # "Arrivals / Immigration"
    common_mistake: Optional[str] = None
    needs: Optional[list[str]] = None    # ["passport", "boarding_pass"]
    image_key: Optional[str] = None      # "arrivals", "security", "departures", "gate"


class MCTResult(SourcedModel):
    """最短中转时间（MCT）量化结果。"""
    mct_minutes: Optional[int] = None     # 官方 MCT（可能未知）
    actual_need_minutes: int              # 我们计算的实际需求
    transit_duration_minutes: int         # 总中转时长
    buffer_minutes: int                   # transit_duration - actual_need
    time_pressure: TimePressure


class ConcourseMapping(BaseModel):
    """DOH 专属：登机口前缀 → concourse 映射。

    示例：
      "C18" → concourse="C", gate_number=18, is_range=False
      "3-6" → concourse=None, gate_number=None, is_range=True
    """
    gate: str
    concourse: Optional[str] = None
    gate_number: Optional[int] = None
    is_range: bool = False


class CardSpec(BaseModel):
    """分享页单张卡片的规格定义。"""
    card_type: Literal[
        "conclusion",
        "step_flow",
        "airport_map",
        "queue",
        "time_budget",
        "baggage",
        "offline_pack",
        "delay_emergency",
    ]
    title: str
    visible: bool = True
    data: dict  # 卡片类型特定的载荷


# --- 顶层计划模型 ---

class TransitPlan(SourcedModel):
    """Mode A 完整转机计划 — 产品的核心输出。

    POST /v1/plan 返回此模型，分享页据此渲染 7 张卡片。
    source_type 标注整个计划的主要数据来源层级。
    """
    plan_id: str
    created_at: datetime
    expires_at: datetime  # 分享链接 24 小时过期

    # 输入上下文
    transit_airport: Airport
    inbound_flight: Flight
    outbound_flight: Flight
    transit_duration_minutes: int

    # 核心决策（每个子模型也独立带 source_type）
    immigration: ImmigrationDecision
    baggage_decision: BaggageDecision
    visa_check: VisaCheck
    needs_terminal_change: bool
    time_pressure: TimePressure

    # 详细结果
    mct: MCTResult
    steps: list[TransitStep]
    queues: list[QueueInfo]
    concourse_mapping: Optional[ConcourseMapping] = None  # DOH 专属

    # 前端渲染用卡片规格
    cards: list[CardSpec]

    # 离线信息包
    airline_hotline: Optional[str] = None
    airport_info_desk: Optional[str] = None
    free_wifi: Optional[str] = None

    # 分享
    share_url: Optional[str] = None

    # 数据完整性标记
    queue_data_available: bool = True

    # 请求上下文回显（供前端显示"按XX判断"meta 条）
    request_meta: Optional[dict] = None


class AlternativeFlight(SourcedModel):
    """备选航班（延误应急时推荐的后续航班）。

    当延误判定为 unlikely/impossible 时，从 Aviationstack 查询
    同日从中转机场出发、飞往同一目的地的后续航班。
    """
    flight_iata: str                        # "QR789"
    airline_name: Optional[str] = None
    scheduled_departure: Optional[datetime] = None
    scheduled_arrival: Optional[datetime] = None
    arrival_iata: Optional[str] = None      # 目的地机场 IATA 代码
    gate: Optional[str] = None
    same_airline: bool = False              # 是否与原航班同航司
    rebooking_note: str = ""                # 改签建议（如"联程票可免费改签"）


class DelayPlan(SourcedModel):
    """Mode B 延误应急计划。"""
    plan_id: str
    created_at: datetime
    expires_at: datetime

    # 输入上下文
    transit_airport: Airport
    inbound_flight: Flight
    outbound_flight: Flight
    delay_minutes: int
    original_transit_minutes: int
    remaining_transit_minutes: int

    # 核心判定
    verdict: DelayVerdict
    mct_minutes: Optional[int] = None
    actual_need_minutes: int

    # 行动方案
    rush_steps: Optional[list[TransitStep]] = None   # 赶得上时的抢时间步骤
    rebooking_info: Optional[dict] = None             # 赶不上时的改签信息
    alternative_flights: Optional[list[AlternativeFlight]] = None  # 备选航班

    # 实时追踪
    live_position: Optional[LivePosition] = None

    # 前端渲染用卡片规格
    cards: list[CardSpec]

    # 分享
    share_url: Optional[str] = None


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# API 请求 / 响应模型
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class PlanRequest(BaseModel):
    """POST /v1/plan 请求体。"""
    inbound_flight: str       # "QR123"
    outbound_flight: str      # "QR456"
    transit_airport: str      # "DOH"
    flight_date: Optional[str] = None  # YYYY-MM-DD，默认今天
    nationality: str = "CN"
    final_destination_iata: Optional[str] = None  # 用户显式指定终点，优先级最高
    has_checked_baggage: Optional[bool] = None
    baggage_tag_destination: Optional[str] = None
    separate_ticket: Optional[bool] = None
    is_codeshare: Optional[bool] = None
    is_interline: Optional[bool] = None


class DelayRequest(BaseModel):
    """POST /v1/delay 请求体。"""
    inbound_flight: str
    outbound_flight: str
    transit_airport: str
    delay_minutes: int
    flight_date: Optional[str] = None
    nationality: Optional[str] = None


class BaggageCheckRequest(BaseModel):
    """独立行李查询请求体（plan 的子集）。"""
    inbound_flight: str
    outbound_flight: str
    transit_airport: str
    baggage_tag_destination: Optional[str] = None
    final_destination_iata: Optional[str] = None
    separate_ticket: Optional[bool] = None
    is_codeshare: Optional[bool] = None
