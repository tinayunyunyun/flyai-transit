"""
S1 Review 自动验证 — 替代人工 review。

检查所有 S1 验收条件：
  - models.py 中关键模型都有 source_type 扁平字段
  - FlightStatus 能反序列化三个 golden fixture
  - 各 fixture 的关键字段值正确
  - SPEC.md 存在且为中文
"""

import inspect
import json
import re
from pathlib import Path

import pytest

from app.models import (
    AlternativeFlight,
    AviationstackResponse,
    BaggageDecision,
    DelayPlan,
    Flight,
    FlightStatus,
    ImmigrationDecision,
    MCTResult,
    QueueInfo,
    SourceType,
    TransitPlan,
    TransitStep,
    VisaCheck,
)

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "aviationstack"
SPEC_PATH = Path(__file__).parent.parent / "docs" / "SPEC.md"


def load_fixture(name: str) -> dict:
    path = FIXTURE_DIR / name
    assert path.exists(), f"Fixture 不存在: {path}"
    with open(path) as f:
        return json.load(f)


# ── 1. source_type 扁平字段检查 ─────────────────────────────────────────────


class TestSourceTypeFields:
    """验证所有事实性判断模型都直接携带 source_type / source_url / fetched_at。"""

    @pytest.mark.parametrize(
        "model_cls",
        [
            BaggageDecision,
            VisaCheck,
            MCTResult,
            TransitPlan,
            DelayPlan,
            ImmigrationDecision,
            QueueInfo,
            TransitStep,
            Flight,
            AlternativeFlight,
        ],
    )
    def test_has_source_type_field(self, model_cls):
        """每个事实性模型都必须有 source_type 字段。"""
        fields = model_cls.model_fields
        assert "source_type" in fields, (
            f"{model_cls.__name__} 缺少 source_type 字段"
        )

    @pytest.mark.parametrize(
        "model_cls",
        [
            BaggageDecision,
            VisaCheck,
            MCTResult,
            TransitPlan,
            DelayPlan,
            ImmigrationDecision,
            QueueInfo,
            TransitStep,
            Flight,
            AlternativeFlight,
        ],
    )
    def test_has_source_url_field(self, model_cls):
        """每个事实性模型都必须有 source_url 字段。"""
        fields = model_cls.model_fields
        assert "source_url" in fields, (
            f"{model_cls.__name__} 缺少 source_url 字段"
        )

    @pytest.mark.parametrize(
        "model_cls",
        [
            BaggageDecision,
            VisaCheck,
            MCTResult,
            TransitPlan,
            DelayPlan,
            ImmigrationDecision,
            QueueInfo,
            TransitStep,
            Flight,
            AlternativeFlight,
        ],
    )
    def test_has_fetched_at_field(self, model_cls):
        """每个事实性模型都必须有 fetched_at 字段。"""
        fields = model_cls.model_fields
        assert "fetched_at" in fields, (
            f"{model_cls.__name__} 缺少 fetched_at 字段"
        )

    def test_source_type_default_is_unknown(self):
        """source_type 默认值应为 unknown。"""
        decision = BaggageDecision(
            verdict="unknown",
            reason="测试",
            judgment_level=3,
            how_to_confirm="测试",
        )
        assert decision.source_type == SourceType.UNKNOWN

    def test_source_type_accepts_rule(self):
        """source_type 能接受 'rule' 值。"""
        check = VisaCheck(
            verdict="unknown",
            summary="测试",
            source_type="rule",
            source_url="https://example.com",
        )
        assert check.source_type == SourceType.RULE

    def test_baggage_judgment_level_is_1_to_3(self):
        """行李判断级别改为三级（1-3），不再是四级。"""
        for level in (1, 2, 3):
            d = BaggageDecision(
                verdict="unknown", reason="测试",
                judgment_level=level, how_to_confirm="测试",
            )
            assert d.judgment_level == level
        with pytest.raises(Exception):
            BaggageDecision(
                verdict="unknown", reason="测试",
                judgment_level=4, how_to_confirm="测试",
            )

    def test_alternative_flight_model(self):
        """AlternativeFlight 模型能正常构造且带 source_type。"""
        af = AlternativeFlight(
            flight_iata="QR789",
            airline_name="Qatar Airways",
            same_airline=True,
            rebooking_note="联程票可免费改签",
            source_type="rule",
        )
        assert af.flight_iata == "QR789"
        assert af.same_airline is True
        assert af.source_type == SourceType.RULE

    def test_delay_plan_has_alternative_flights_field(self):
        """DelayPlan 必须有 alternative_flights 字段。"""
        assert "alternative_flights" in DelayPlan.model_fields


# ── 2. FlightStatus fixture 反序列化 ────────────────────────────────────────


class TestFixtureDeserialization:
    """验证三个 golden fixture 都能正确反序列化。"""

    def test_scheduled_fixture(self):
        """qr570_scheduled: scheduled 状态，gate 范围值 "3-6"。"""
        raw = load_fixture("qr570_scheduled.json")
        resp = AviationstackResponse.model_validate(raw)
        flight = resp.data[0]
        assert flight.flight_status == "scheduled"
        assert flight.departure.gate == "3-6"
        assert isinstance(flight.departure.gate, str)

    def test_active_fixture(self):
        """qr123_active: active 状态，live 不为 None，完整位置数据。"""
        raw = load_fixture("qr123_active.json")
        resp = AviationstackResponse.model_validate(raw)
        flight = resp.data[0]

        # live 不为 None
        assert flight.live is not None
        # latitude 约等于 31.11
        assert flight.live.latitude == pytest.approx(31.11, abs=0.1)
        # gate == "C18"
        assert flight.departure.gate == "C18"
        # delay == 20
        assert flight.departure.delay == 20

    def test_landed_fixture(self):
        """qr123_landed: landed 状态，live 为 None。"""
        raw = load_fixture("qr123_landed.json")
        resp = AviationstackResponse.model_validate(raw)
        flight = resp.data[0]

        assert flight.flight_status == "landed"
        assert flight.live is None


# ── 3. SPEC.md 中文内容检查 ──────────────────────────────────────────────────


class TestSpecDoc:
    """验证 SPEC.md 存在、包含必要关键词、且为中文。"""

    @pytest.fixture
    def spec_content(self) -> str:
        assert SPEC_PATH.exists(), f"SPEC.md 不存在: {SPEC_PATH}"
        return SPEC_PATH.read_text(encoding="utf-8")

    def test_spec_exists(self, spec_content: str):
        """SPEC.md 文件存在且非空。"""
        assert len(spec_content) > 100

    @pytest.mark.parametrize(
        "keyword",
        ["行李", "签证", "MCT", "延误", "concourse"],
    )
    def test_spec_contains_keywords(self, spec_content: str, keyword: str):
        """SPEC.md 必须包含五个关键业务词。"""
        assert keyword.lower() in spec_content.lower(), (
            f"SPEC.md 缺少关键词: {keyword}"
        )

    def test_spec_is_chinese(self, spec_content: str):
        """SPEC.md 不应包含连续 5 个以上英文单词的行（代码块和字段名除外）。

        排除规则：
          - 以 ``` 开头的行（代码块标记）
          - 在 ``` 代码块内部的行
          - 以 | 开头的行中的代码字段名（如 source_type, transit_airport）
          - 纯标点/符号行
        """
        lines = spec_content.split("\n")
        in_code_block = False
        # 匹配连续 5 个以上纯 ASCII 英文单词（不含下划线标识符、不含路径）
        english_run = re.compile(r"(?<![`/])\b[A-Za-z]{2,}(?:\s+[A-Za-z]{2,}){4,}\b(?![`/])")
        violations = []

        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            # 跟踪代码块状态
            if stripped.startswith("```"):
                in_code_block = not in_code_block
                continue
            if in_code_block:
                continue
            # 跳过表格行中的代码字段名
            if stripped.startswith("|"):
                continue
            # 跳过空行和纯标题标记
            if not stripped or stripped.startswith("#"):
                # 标题行也需要检查
                if stripped.startswith("#"):
                    check_line = re.sub(r"#+ ", "", stripped)
                    if english_run.search(check_line):
                        violations.append((i, stripped))
                continue
            # 检查正文行
            if english_run.search(stripped):
                violations.append((i, stripped))

        assert not violations, (
            f"SPEC.md 包含连续 5+ 英文单词的行（应为中文）:\n"
            + "\n".join(f"  第 {n} 行: {l}" for n, l in violations[:5])
        )
