"""
行李重托运判断 — 三级优先体系。

优先级（数字越小越优先，高优先级覆盖低优先级）：
  1 = 柜台工作人员确认 + 行李小票/回执       → source_type: rule
  2 = 票务结构 + 第三方接口（航司规则/IATA）  → source_type: rule
  3 = 通用经验（信息不足时的兜底）            → source_type: experience

每次判断都必须包含 how_to_confirm 指引（SPEC §2.2）。

详见 docs/SPEC.md 第 2 节。
"""

from typing import Optional

from app.models import BaggageDecision, BaggageVerdict, SourceType

# 行李小票查看指引（SPEC §2.2，每次判断必须包含）
_HOW_TO_CONFIRM_GUIDE = (
    "查看行李小票：① 条形码挂条上最后一个三字码是否为最终目的地（如 LHR）；"
    "② 行程有几段——只有一段说明行李仅到中转机场；"
    "③ 有无 INTERLINE / ONLINE 标记（跨航司或同航司联运标识）。"
    '到值机柜台主动询问："请帮我确认这件托运行李是不是直挂到最终目的地。"'
)


def judge_baggage(
    transit_airport_iata: str,
    inbound_airline: str,
    outbound_airline: str,
    baggage_tag_destination: Optional[str] = None,
    final_destination_iata: Optional[str] = None,
    separate_ticket: Optional[bool] = None,
    is_codeshare: Optional[bool] = None,
    is_interline: Optional[bool] = None,
    staff_confirmed_through: Optional[bool] = None,
) -> BaggageDecision:
    """执行三级行李重托运判断。

    Args:
        transit_airport_iata: 中转机场 IATA 代码（如 "DOH"）。
        inbound_airline: 入境航班航司 IATA 代码（如 "QR"）。
        outbound_airline: 出境航班航司 IATA 代码（如 "CX"）。
        baggage_tag_destination: 行李小票上的终点三字码（用于 Level 1 判断）。
        final_destination_iata: 旅客最终目的地三字码（用于对比行李小票）。
        separate_ticket: 是否分开购票（True = 非联程票）。
        is_codeshare: 是否代码共享航班。
        is_interline: 航司间是否有 IATA Interline 协议。
        staff_confirmed_through: 值机柜台人员是否确认行李直挂（Level 1 最高证据）。

    Returns:
        BaggageDecision，含 verdict / reason / judgment_level / source_type。
    """
    same_airline = inbound_airline.strip().upper() == outbound_airline.strip().upper()

    # ── Level 1：柜台确认（最高证据）──────────────────────────────────────────
    if staff_confirmed_through is not None:
        if staff_confirmed_through:
            return BaggageDecision(
                verdict=BaggageVerdict.LIKELY_THROUGH,
                reason="值机柜台工作人员已明确确认行李直挂至最终目的地。",
                judgment_level=1,
                how_to_confirm=_HOW_TO_CONFIRM_GUIDE,
                source_type=SourceType.RULE,
                source_url=None,
                fetched_at=None,
            )
        else:
            return BaggageDecision(
                verdict=BaggageVerdict.RECHECK_REQUIRED,
                reason="值机柜台工作人员明确告知需在中转机场重新办理行李托运。",
                judgment_level=1,
                how_to_confirm=_HOW_TO_CONFIRM_GUIDE,
                source_type=SourceType.RULE,
                source_url=None,
                fetched_at=None,
            )

    # Level 1：行李小票终点匹配
    if baggage_tag_destination is not None:
        tag_dest = baggage_tag_destination.strip().upper()
        transit_iata = transit_airport_iata.strip().upper()

        if final_destination_iata and tag_dest == final_destination_iata.strip().upper():
            return BaggageDecision(
                verdict=BaggageVerdict.LIKELY_THROUGH,
                reason=(
                    f"行李小票终点三字码（{tag_dest}）与最终目的地一致，"
                    "行李大概率直挂——请以小票上的实际终点为准。"
                ),
                judgment_level=1,
                how_to_confirm=_HOW_TO_CONFIRM_GUIDE,
                tag_destination=tag_dest,
                source_type=SourceType.RULE,
                source_url=None,
                fetched_at=None,
            )
        elif tag_dest == transit_iata:
            return BaggageDecision(
                verdict=BaggageVerdict.RECHECK_REQUIRED,
                reason=(
                    f"行李小票终点三字码（{tag_dest}）仅到中转机场，"
                    f"需在 {transit_iata} 提取行李并重新办理托运。"
                ),
                judgment_level=1,
                how_to_confirm=_HOW_TO_CONFIRM_GUIDE,
                tag_destination=tag_dest,
                source_type=SourceType.RULE,
                source_url=None,
                fetched_at=None,
            )

    # ── Level 2：票务结构 + 第三方接口 ────────────────────────────────────────
    if any(v is not None for v in (separate_ticket, is_codeshare, is_interline)):

        # 分开购票 → 航司通常无义务直挂
        if separate_ticket is True:
            return BaggageDecision(
                verdict=BaggageVerdict.RECHECK_REQUIRED,
                reason=(
                    "分开购票时，航司通常无义务提供行李直挂服务，"
                    "需在中转机场自行提取行李并重新办理托运。"
                ),
                judgment_level=2,
                how_to_confirm=_HOW_TO_CONFIRM_GUIDE,
                is_interline=is_interline,
                is_codeshare=is_codeshare,
                source_type=SourceType.RULE,
                source_url=None,
                fetched_at=None,
            )

        # 同一航司 / 代码共享 / Interline → 大概率直挂
        if same_airline or is_codeshare is True or is_interline is True:
            reasons: list[str] = []
            if same_airline:
                reasons.append("同一航司运营")
            if is_codeshare:
                reasons.append("代码共享航班")
            if is_interline:
                reasons.append("有 IATA Interline 协议")
            reason_str = "、".join(reasons) + "，行李大概率直挂至最终目的地（以行李小票为最终依据）。"
            return BaggageDecision(
                verdict=BaggageVerdict.LIKELY_THROUGH,
                reason=reason_str,
                judgment_level=2,
                how_to_confirm=_HOW_TO_CONFIRM_GUIDE,
                is_interline=is_interline,
                is_codeshare=is_codeshare,
                source_type=SourceType.RULE,
                source_url=None,
                fetched_at=None,
            )

        # separate_ticket=False 且无其他信息 → 同一订单，给予较高置信度
        if separate_ticket is False:
            return BaggageDecision(
                verdict=BaggageVerdict.LIKELY_THROUGH,
                reason="同一订单购票，行李通常可直挂，但请以行李小票终点三字码为最终依据。",
                judgment_level=2,
                how_to_confirm=_HOW_TO_CONFIRM_GUIDE,
                source_type=SourceType.RULE,
                source_url=None,
                fetched_at=None,
            )

    # ── Level 3：通用经验（兜底，信息不足）────────────────────────────────────
    return BaggageDecision(
        verdict=BaggageVerdict.UNKNOWN,
        reason=(
            "当前信息不足，无法确定行李是否直挂。"
            "按经验，不同航司分段购票时大概率需要在中转机场重新托运，"
            "建议主动向值机柜台确认。"
        ),
        judgment_level=3,
        how_to_confirm=_HOW_TO_CONFIRM_GUIDE,
        source_type=SourceType.EXPERIENCE,
        source_url=None,
        fetched_at=None,
    )
