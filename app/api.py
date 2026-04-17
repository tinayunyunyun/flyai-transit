"""
flyai-transit — FastAPI route implementations.

Endpoints:
  POST /v1/plan    — Generate transit plan (Mode A)
  POST /v1/delay   — Generate delay emergency plan (Mode B)
  GET  /v1/baggage — Standalone baggage re-check judgment
  GET  /plan/{id}  — Retrieve a previously generated plan (share page data)
  GET  /health     — Health check

Plans are stored in a diskcache with 24-hour TTL.
All development MUST use AVIATIONSTACK_USE_FIXTURE=1 to avoid consuming real API quota.
"""

from pathlib import Path

import diskcache
from fastapi import FastAPI, HTTPException

from fastapi.responses import JSONResponse
from pydantic import ValidationError

from app.core.baggage import judge_baggage
from app.core.compose import FlightCancelledException, compose_delay_plan, compose_transit_plan
from app.models import (
    BaggageCheckRequest,
    BaggageDecision,
    DelayPlan,
    DelayRequest,
    PlanRequest,
    TransitPlan,
)

# ── Plan store ────────────────────────────────────────────────────────────────
_PLANS_CACHE_DIR = Path(__file__).parent.parent / ".cache" / "flyai-transit-plans"
_PLANS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
_plan_store = diskcache.Cache(str(_PLANS_CACHE_DIR))
_PLAN_TTL = 24 * 3600  # 24 hours

app = FastAPI(
    title="flyai-transit",
    description="International airport transit smart guide API",
    version="0.1.0",
)


@app.exception_handler(ValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(status_code=422, content={"detail": str(exc)})


# ── Helpers ───────────────────────────────────────────────────────────────────

def _store_plan(plan_id: str, plan: TransitPlan | DelayPlan) -> None:
    """Persist a plan in the store with 24-hour TTL."""
    _plan_store.set(plan_id, plan.model_dump(mode="json"), expire=_PLAN_TTL)


def _load_plan(plan_id: str) -> dict | None:
    """Retrieve a plan dict from the store, or None if expired/missing."""
    return _plan_store.get(plan_id)


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.post("/v1/plan", response_model=TransitPlan)
async def create_plan(req: PlanRequest) -> TransitPlan:
    """Generate a complete transit plan (Mode A).

    Fetches real-time flight status (or fixture), applies MCT / baggage / visa
    rules, and assembles a card-based plan. The plan is stored for 24 h so
    GET /plan/{id} can retrieve it.
    """
    try:
        plan = await compose_transit_plan(req)
    except FlightCancelledException as e:
        raise HTTPException(status_code=409, detail=str(e))
    _store_plan(plan.plan_id, plan)
    return plan


@app.post("/v1/delay", response_model=DelayPlan)
async def create_delay_plan(req: DelayRequest) -> DelayPlan:
    """Generate a delay emergency plan (Mode B).

    Calculates whether the connection is still feasible given the delay,
    and produces either a rush plan or rebooking guidance.
    """
    try:
        plan = await compose_delay_plan(req)
    except FlightCancelledException as e:
        raise HTTPException(status_code=409, detail=str(e))
    _store_plan(plan.plan_id, plan)
    return plan


@app.get("/plan/{plan_id}")
async def get_plan(plan_id: str) -> dict:
    """Retrieve a previously generated plan by ID.

    Plans expire after 24 hours. Used by the Next.js share page to
    fetch data for rendering. Returns the raw plan dict (TransitPlan or DelayPlan).
    """
    data = _load_plan(plan_id)
    if data is None:
        raise HTTPException(status_code=404, detail="Plan not found or expired")
    return data


@app.post("/v1/baggage", response_model=BaggageDecision)
async def check_baggage(req: BaggageCheckRequest) -> BaggageDecision:
    """独立行李重托运判断。

    使用三级优先判断体系，无需生成完整转机计划。
    """
    inbound_airline = req.inbound_flight[:2].upper() if len(req.inbound_flight) >= 2 else "??"
    outbound_airline = req.outbound_flight[:2].upper() if len(req.outbound_flight) >= 2 else "??"

    return judge_baggage(
        transit_airport_iata=req.transit_airport,
        inbound_airline=inbound_airline,
        outbound_airline=outbound_airline,
        baggage_tag_destination=req.baggage_tag_destination,
        final_destination_iata=req.final_destination_iata,
        separate_ticket=req.separate_ticket,
        is_codeshare=req.is_codeshare,
    )


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok", "version": "0.1.0"}
