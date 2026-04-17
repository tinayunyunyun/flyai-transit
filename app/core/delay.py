"""
Mode B — 延误应急逻辑。

前序航班延误时判断：
  1. 中转连接是否仍然可行（CAN_MAKE_IT / UNLIKELY / IMPOSSIBLE）
  2. 可行   → 生成抢时间步骤
  3. 不可行 → 生成改签指南 + 备选航班推荐

核心公式（SPEC §4.1）：
  remaining_transit = original_transit - delay_minutes
  CAN_MAKE_IT  → remaining > actual_need + 15 分钟安全余量
  UNLIKELY      → actual_need < remaining ≤ actual_need + 15
  IMPOSSIBLE    → remaining ≤ actual_need

备选航班排序优先级（SPEC §4.3）：
  1（最优）同航司后续直飞航班
  2        同联盟航司
  3        其他航司

输出必须包含 mct_minutes / remaining_transit_minutes / actual_need_minutes / verdict
四个量化字段（SPEC §4.4）。

当 verdict 为 unlikely / impossible 时，alternative_flights 必须非空（SPEC §4.3）。
"""

import logging
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from app.models import (
    Airport,
    AlternativeFlight,
    CardSpec,
    DelayPlan,
    DelayVerdict,
    Flight,
    LivePosition,
    MCTResult,
    QueueInfo,
    SourceType,
    TransitStep,
)

logger = logging.getLogger(__name__)

# 安全余量：SPEC §4.1
_SAFETY_MARGIN_MINUTES = 15

# 分享链接有效期
_PLAN_EXPIRES_HOURS = 24


def _sort_alternatives(
    alternatives: list[AlternativeFlight],
) -> list[AlternativeFlight]:
    """按推荐优先级排序备选航班。

    优先级：same_airline=True > 其他，同级内按计划起飞时间升序。
    （SPEC §4.3 — 联盟信息不在 AlternativeFlight 模型中，仅按航司区分。）
    """

    def _sort_key(f: AlternativeFlight):
        same_airline_rank = 0 if f.same_airline else 1
        dep = f.scheduled_departure or datetime.max.replace(tzinfo=timezone.utc)
        return (same_airline_rank, dep)

    return sorted(alternatives, key=_sort_key)


def _make_fallback_alternative(outbound_flight: Flight) -> AlternativeFlight:
    """当无法查询实时航班时，生成兜底占位提示。"""
    airline_label = outbound_flight.airline_name or outbound_flight.airline_iata
    return AlternativeFlight(
        flight_iata=f"{outbound_flight.airline_iata}???",
        airline_name=airline_label,
        scheduled_departure=None,
        scheduled_arrival=None,
        arrival_iata=outbound_flight.arrival_iata,
        gate=None,
        same_airline=True,
        rebooking_note=(
            f"请直接前往 {airline_label} 值机柜台或致电客服，"
            "说明航班延误情况并请求安排下一班次。联程票旅客航司有义务免费改签。"
        ),
        source_type=SourceType.UNKNOWN,
        source_url=None,
        fetched_at=None,
    )


def _build_rush_steps(
    transit_airport_iata: str,
    inbound_flight: Flight,
    outbound_flight: Flight,
) -> list[TransitStep]:
    """生成抢时间转机步骤（CAN_MAKE_IT / UNLIKELY 时适用）。"""
    airport = transit_airport_iata.upper()
    steps: list[TransitStep] = [
        TransitStep(
            step_number=1,
            title="第一时间通知机组",
            description="落地前可告知乘务员你有紧张的转机时间，请求优先下机。",
            estimated_minutes=0,
            needs=["boarding_pass"],
            image_key="arrivals",
            source_type=SourceType.EXPERIENCE,
            source_url=None,
            fetched_at=None,
        ),
        TransitStep(
            step_number=2,
            title="直奔转机安检",
            description=(
                f'下机后跟随 "Transfer / Transit" 指示牌，'
                f"直接前往 {airport} 转机安检通道——跳过所有非必要商业区。"
            ),
            estimated_minutes=5,
            follow_signs="Transfer / Transit",
            common_mistake="误走入境通道（Immigration / Arrival）会浪费大量时间",
            needs=["boarding_pass", "passport"],
            image_key="security",
            source_type=SourceType.RULE,
            source_url=None,
            fetched_at=None,
        ),
        TransitStep(
            step_number=3,
            title="快速通过安检",
            description=(
                "提前将液体、笔记本电脑取出放入筐内；穿戴尽量简单减少耗时。"
                "紧急情况可向安检人员说明，部分机场设有快速通道。"
            ),
            estimated_minutes=10,
            needs=["boarding_pass", "passport"],
            image_key="security",
            source_type=SourceType.EXPERIENCE,
            source_url=None,
            fetched_at=None,
        ),
        TransitStep(
            step_number=4,
            title=f"前往登机口 {outbound_flight.departure_gate or '（待确认）'}",
            description=(
                f"直奔出发登机口，不要在免税店或餐厅停留。"
                f"登机口：{outbound_flight.departure_gate or '请查看登机牌或机场显示屏'}。"
            ),
            estimated_minutes=10,
            follow_signs=f"Gate {outbound_flight.departure_gate or 'TBD'}",
            needs=["boarding_pass", "passport"],
            image_key="departures",
            source_type=SourceType.RULE,
            source_url=None,
            fetched_at=None,
        ),
        TransitStep(
            step_number=5,
            title="行李处理说明",
            description=(
                "时间紧张时，优先确保本人登机。"
                "托运行李若未能随机转运，可在目的地凭行李牌向航司申请追踪，"
                "联程票旅客由航司负责送达。"
            ),
            estimated_minutes=0,
            image_key="gate",
            source_type=SourceType.RULE,
            source_url=None,
            fetched_at=None,
        ),
    ]
    return steps


def _build_rebooking_info(
    outbound_flight: Flight,
    transit_airport: Airport,
) -> dict:
    """生成改签指引（IMPOSSIBLE 时输出）。"""
    return {
        "where_to_go": (
            f"前往 {outbound_flight.airline_name or outbound_flight.airline_iata} "
            f"在 {transit_airport.iata} 的值机柜台或中转服务台。"
        ),
        "airline_obligation": (
            "若持联程机票（同一 PNR/订单），"
            "因航班延误导致误机属航司责任，航司有义务免费安排下一班次并提供候机餐饮/住宿。"
        ),
        "separate_ticket_risk": (
            "若持分开购票，航司无法律义务为你改签另一家航司的航班，"
            "自行误机的损失通常需自费解决——建议购买行程险提前规避风险。"
        ),
        "documents_to_keep": [
            "原航班延误证明（请向机组或地面工作人员索取）",
            "行李托运小票（用于追踪托运行李）",
            "购票凭证 / 电子机票",
            "延误险保单（如有）",
        ],
        "insurance_claim": (
            "携程 / 支付宝等平台购票附赠的延误险通常在延误 2-4 小时后自动赔付，"
            "确认延误后截图留存。"
        ),
    }


def assess_delay(
    transit_airport: Airport,
    inbound_flight: Flight,
    outbound_flight: Flight,
    delay_minutes: int,
    original_transit_minutes: int,
    mct: MCTResult,
    queues: list[QueueInfo] | None = None,
    live_position: Optional[LivePosition] = None,
    alternative_flights: list[AlternativeFlight] | None = None,
) -> DelayPlan:
    """评估延误情况，生成 Mode B 应急计划。

    Args:
        transit_airport: 中转机场（含 curated 知识）。
        inbound_flight: 延误的入境航班。
        outbound_flight: 目标出境航班。
        delay_minutes: 当前延误分钟数（相对于计划起飞）。
        original_transit_minutes: 原始计划中转时长（落地到下一班起飞）。
        mct: 预计算的 MCT 结果（含 actual_need_minutes）。
        queues: 实时排队数据（可选，MCT 已将其纳入 actual_need）。
        live_position: 航机实时位置（可选，用于小地图展示）。
        alternative_flights: 已查询的备选航班列表（由 fetchers 层提供）。
            当 verdict 为 unlikely/impossible 时，若此参数为空，
            将自动插入兜底提示条目。

    Returns:
        DelayPlan，含 verdict / rush_steps / rebooking_info / alternative_flights / cards。
    """
    remaining_transit_minutes = original_transit_minutes - delay_minutes
    actual_need_minutes = mct.actual_need_minutes
    mct_minutes = mct.mct_minutes

    # ── Check for outbound flight cancellation ────────────────────────────────
    if outbound_flight.status == "cancelled":
        verdict = DelayVerdict.CANCELLED
    # ── 核心判定（SPEC §4.1）──────────────────────────────────────────────────
    elif remaining_transit_minutes > actual_need_minutes + _SAFETY_MARGIN_MINUTES:
        verdict = DelayVerdict.CAN_MAKE_IT
    elif remaining_transit_minutes > actual_need_minutes:
        verdict = DelayVerdict.UNLIKELY
    else:
        verdict = DelayVerdict.IMPOSSIBLE

    # ── 备选航班（UNLIKELY / IMPOSSIBLE / CANCELLED 时必须非空）───────────────
    final_alternatives: Optional[list[AlternativeFlight]] = None
    rush_steps: Optional[list[TransitStep]] = None
    rebooking_info: Optional[dict] = None

    if verdict == DelayVerdict.CANCELLED:
        rebooking_info = {
            "where_to_go": "航班已取消，请前往改签柜台",
            **_build_rebooking_info(outbound_flight, transit_airport),
        }
        alts = alternative_flights or []
        if not alts:
            alts = [_make_fallback_alternative(outbound_flight)]
        final_alternatives = _sort_alternatives(alts)
    elif verdict == DelayVerdict.CAN_MAKE_IT:
        rush_steps = _build_rush_steps(
            transit_airport.iata, inbound_flight, outbound_flight
        )
    elif verdict == DelayVerdict.UNLIKELY:
        rush_steps = _build_rush_steps(
            transit_airport.iata, inbound_flight, outbound_flight
        )
        rebooking_info = _build_rebooking_info(outbound_flight, transit_airport)
        alts = alternative_flights or []
        if not alts:
            alts = [_make_fallback_alternative(outbound_flight)]
        final_alternatives = _sort_alternatives(alts)
    else:  # IMPOSSIBLE
        rebooking_info = _build_rebooking_info(outbound_flight, transit_airport)
        alts = alternative_flights or []
        if not alts:
            alts = [_make_fallback_alternative(outbound_flight)]
        final_alternatives = _sort_alternatives(alts)

    # ── 卡片规格 ──────────────────────────────────────────────────────────────
    cards: list[CardSpec] = [
        CardSpec(
            card_type="delay_emergency",
            title="延误应急方案",
            visible=True,
            data={
                "verdict": verdict.value,
                "remaining_transit_minutes": remaining_transit_minutes,
                "actual_need_minutes": actual_need_minutes,
                "mct_minutes": mct_minutes,
                "delay_minutes": delay_minutes,
                "safety_margin_minutes": _SAFETY_MARGIN_MINUTES,
            },
        )
    ]

    if live_position and inbound_flight.status == "active":
        cards.append(
            CardSpec(
                card_type="airport_map",
                title="实时航机位置",
                visible=True,
                data={
                    "latitude": live_position.latitude,
                    "longitude": live_position.longitude,
                    "altitude": live_position.altitude,
                    "speed_horizontal": live_position.speed_horizontal,
                    "direction": live_position.direction,
                    "updated": live_position.updated.isoformat() if live_position.updated else None,
                },
            )
        )

    # ── 组装 DelayPlan ────────────────────────────────────────────────────────
    now = datetime.now(tz=timezone.utc)
    return DelayPlan(
        plan_id=str(uuid.uuid4()),
        created_at=now,
        expires_at=now + timedelta(hours=_PLAN_EXPIRES_HOURS),
        transit_airport=transit_airport,
        inbound_flight=inbound_flight,
        outbound_flight=outbound_flight,
        delay_minutes=delay_minutes,
        original_transit_minutes=original_transit_minutes,
        remaining_transit_minutes=remaining_transit_minutes,
        verdict=verdict,
        mct_minutes=mct_minutes,
        actual_need_minutes=actual_need_minutes,
        rush_steps=rush_steps,
        rebooking_info=rebooking_info,
        alternative_flights=final_alternatives,
        live_position=live_position,
        cards=cards,
        share_url=None,
        source_type=SourceType.RULE,
        source_url=None,
        fetched_at=now,
    )
