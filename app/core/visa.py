"""
签证 / 入境规则引擎 — 严格白名单机制。

安全约束（SPEC §3）：
  签证结论只允许来自两个来源：
    1. visa_whitelist.json（人工 curated，附官方 URL）
    2. 明确的 "unknown" 兜底：请以航司柜台/机场官方/出入境管理部门为准

  未匹配 → 一律返回 unknown，绝不猜测，绝不用经验数据替代签证结论。

禁止输出（SPEC §3.5）：
  - "Shore Pass" / "岸上许可"（邮轮概念，与航空转机无关）
  - "肯定可以过境免签" / 任何无条件的签证肯定表述
  - 未引用 visa_whitelist.json 条目的签证结论

DOH 96 小时过境免签（SPEC §3.3）：
  中国护照在满足所有条件时可免签过境最长 96 小时。
  输出中必须列出所有条件，且始终包含免责声明。
"""

import json
import logging
from pathlib import Path
from typing import Optional

from app.models import ImmigrationDecision, SourceType, VisaCheck, VisaVerdict

logger = logging.getLogger(__name__)

# 白名单文件路径 — 指向 app/knowledge/visa_whitelist.json（三层验证过的精校版本，
# 含 airside / 中卡 2018 互免 / QR96h 多条目）。旧的 app/core/visa_whitelist.json 已移除。
_WHITELIST_PATH = Path(__file__).parent.parent / "knowledge" / "visa_whitelist.json"

# 已知机场入境规则（SPEC §3.4）—— 是否需要过边检，与签证独立
_IMMIGRATION_RULES: dict[str, dict] = {
    "NRT": {
        "required": True,
        "reason": "日本要求所有转机旅客入境并通过海关，必须提取行李过海关后重新托运。",
        "source_url": "https://www.narita-airport.jp/en/guide/transit/",
    },
    "HND": {
        "required": True,
        "reason": "日本要求所有转机旅客入境并通过海关，必须提取行李过海关后重新托运。",
        "source_url": None,
    },
    "HKG": {
        "required": False,
        "reason": "香港有国际转机通道（airside transit），不离开转机区无需过边检。"
                  "分开购票时除外，请向柜台确认。",
        "source_url": "https://www.hongkongairport.com/en/transport/transit-transfer/",
    },
    "SIN": {
        "required": False,
        "reason": "新加坡樟宜机场设有专用转机区，不离开转机区无需入境。",
        "source_url": "https://www.changiairport.com/en/airport-guide/transit.html",
    },
    "ICN": {
        "required": False,
        "reason": "仁川机场提供 24 小时内 TWOV（过境免签），"
                  "请在出发前确认当前 TWOV 政策是否仍然有效。",
        "source_url": None,
    },
    "DOH": {
        "required": False,
        "reason": "哈马德国际机场（DOH）为单航站楼结构，国际中转无需过边检，"
                  "直接走转机安检通道即可。",
        "source_url": "https://dohahamadairport.com/airport-guide/at-the-airport/transfers",
    },
}

_DEFAULT_DISCLAIMER = (
    "过境签证政策可能随时变更，请以实际承运航司值机柜台、机场边检，"
    "以及目的地国驻华使馆的最新要求为准。"
)


def _load_whitelist() -> dict:
    """从 JSON 文件加载签证白名单。"""
    try:
        with open(_WHITELIST_PATH, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        logger.error("Failed to load visa whitelist: %s", exc)
        return {"entries": {}}


def _lookup_entry(
    whitelist: dict,
    airport_iata: str,
    nationality: str,
) -> Optional[dict]:
    """查找白名单中匹配的条目（机场 + 国籍双重匹配）。"""
    airport_entries = whitelist.get("entries", {}).get(airport_iata.upper(), [])
    nat_upper = nationality.strip().upper()
    for entry in airport_entries:
        if entry.get("nationality", "").upper() == nat_upper:
            return entry
    return None


def _unknown_visa(summary: str = "当前未找到适用的免签/过境免签规则，无法给出签证结论。") -> VisaCheck:
    """返回 unknown 兜底结果（安全默认值）。"""
    return VisaCheck(
        verdict=VisaVerdict.UNKNOWN,
        summary=summary,
        conditions=None,
        confidence="low",
        disclaimer=_DEFAULT_DISCLAIMER,
        source_type=SourceType.UNKNOWN,
        source_url=None,
        fetched_at=None,
    )


def check_visa(
    transit_airport_iata: str,
    nationality: Optional[str] = None,
    transit_duration_hours: Optional[float] = None,
    has_onward_ticket: bool = True,
) -> VisaCheck:
    """对照白名单检查签证要求。

    Args:
        transit_airport_iata: 中转机场 IATA 代码。
        nationality: 旅客国籍（ISO 3166-1 alpha-2，如 "CN" 表示中国护照）。
        transit_duration_hours: 计划中转时长（小时）。
        has_onward_ticket: 是否持有已确认的续程机票。

    Returns:
        VisaCheck，含 verdict / conditions / confidence / disclaimer。
        未匹配 → verdict="unknown"，confidence="low"。
    """
    # 国籍未提供 → 无法查询 → unknown
    if not nationality or not nationality.strip():
        return _unknown_visa("未提供国籍信息，无法查询签证要求，请联系航司或使馆确认。")

    whitelist = _load_whitelist()
    entry = _lookup_entry(whitelist, transit_airport_iata, nationality)

    # 白名单未命中 → unknown
    if entry is None:
        return _unknown_visa(
            f"未找到 {transit_airport_iata.upper()} 对 {nationality.upper()} 护照的免签规则，"
            "请以机场官网或目的地国使馆信息为准。"
        )

    # ── 白名单命中，逐项核查条件 ─────────────────────────────────────────────
    failed_conditions: list[str] = []
    uncertain_conditions: list[str] = []

    max_hours: Optional[int] = entry.get("max_hours")
    if max_hours is not None and transit_duration_hours is not None:
        if transit_duration_hours > max_hours:
            failed_conditions.append(
                f"在境时间（{transit_duration_hours:.0f} 小时）超过免签上限（{max_hours} 小时）"
            )

    if not has_onward_ticket:
        failed_conditions.append("缺少已确认的续程机票")

    # 任一条件确定不满足 → 无法适用此规则 → unknown
    if failed_conditions:
        reason = "；".join(failed_conditions)
        return _unknown_visa(
            f"以下条件不满足，无法适用过境免签：{reason}。请提前联系航司或使馆确认是否需要签证。"
        )

    # 所有条件均满足或不确定（uncertain_conditions）
    conditions = list(entry.get("conditions", []))
    confidence: str = entry.get("confidence", "high")
    if uncertain_conditions:
        confidence = "medium"
        conditions = conditions + [f"以下情况不确定，请出发前确认：{c}" for c in uncertain_conditions]

    verdict_str = entry.get("verdict", "unknown")
    try:
        verdict = VisaVerdict(verdict_str)
    except ValueError:
        logger.error("Unknown verdict value in whitelist: %r", verdict_str)
        return _unknown_visa()

    source_urls = entry.get("source_urls", [])
    source_url = source_urls[0] if source_urls else None

    # Entry-level disclaimer overrides the global default (S10).
    disclaimer = entry.get("disclaimer") or _DEFAULT_DISCLAIMER

    return VisaCheck(
        verdict=verdict,
        summary=(
            f"{transit_airport_iata.upper()} 对 {nationality.upper()} 护照提供过境免签，"
            f"最长 {max_hours} 小时，需满足以下所有条件。"
            if verdict == VisaVerdict.TWOV_ELIGIBLE
            else f"签证状态：{verdict.value}（来自白名单规则）。"
        ),
        conditions=conditions if conditions else None,
        confidence=confidence,  # type: ignore[arg-type]
        disclaimer=disclaimer,
        source_type=SourceType.RULE,
        source_url=source_url,
        fetched_at=None,
    )


def check_immigration(
    transit_airport_iata: str,
    inbound_terminal: Optional[str] = None,
    outbound_terminal: Optional[str] = None,
    separate_ticket: bool = False,
) -> ImmigrationDecision:
    """判断是否需要在中转机场过边检。

    Args:
        transit_airport_iata: 中转机场 IATA 代码。
        inbound_terminal: 到达航站楼（部分机场跨楼需入境）。
        outbound_terminal: 出发航站楼。
        separate_ticket: 是否分开购票（分开购票往往需要入境）。

    Returns:
        ImmigrationDecision with required flag and reason.
    """
    iata = transit_airport_iata.strip().upper()
    rule = _IMMIGRATION_RULES.get(iata)

    if rule is None:
        return ImmigrationDecision(
            required=None,
            reason=(
                f"未找到 {iata} 的入境规则，无法确认是否需要过边检。"
                "请以航司指引或机场官网为准。"
            ),
            source_type=SourceType.UNKNOWN,
            source_url=None,
            fetched_at=None,
        )

    required: Optional[bool] = rule["required"]

    # 分开购票时，即使机场支持 airside 转机，也可能需要入境取行李
    if separate_ticket and required is False:
        return ImmigrationDecision(
            required=None,  # 不确定
            reason=(
                f"{iata} 国际转机通常无需入境，"
                "但分开购票时需在此处办理行李托运，可能需要入境，"
                "请向柜台确认具体流程。"
            ),
            source_type=SourceType.RULE,
            source_url=rule.get("source_url"),
            fetched_at=None,
        )

    return ImmigrationDecision(
        required=required,
        reason=rule["reason"],
        source_type=SourceType.RULE,
        source_url=rule.get("source_url"),
        fetched_at=None,
    )
