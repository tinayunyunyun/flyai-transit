/**
 * Maps TransitPlan / DelayPlan JSON to section component props.
 * All mappers are null-safe — missing or null fields get sensible fallbacks.
 */

import type {
  AnyPlan,
  TransitPlan,
  DelayPlan,
  HeroProps,
  StepsProps,
  ImmigrationProps,
  BaggageProps,
  TerminalProps,
  BottomBarProps,
  SourceBadgeVariant,
  SourceType,
} from '../types/plan'
import { resolveHeroImage } from './imageResolver'

/* ── Type guard ── */

export function isPlanDelay(plan: AnyPlan): plan is DelayPlan {
  return 'delay_minutes' in plan && 'verdict' in plan
}

/* ── Hero ── */

export function mapHeroProps(plan: AnyPlan): HeroProps {
  const airport = plan.transit_airport
  const iata = airport.iata ?? 'UNK'
  const isDelay = isPlanDelay(plan)

  const transitMinutes = isDelay
    ? (plan as DelayPlan).remaining_transit_minutes
    : (plan as TransitPlan).transit_duration_minutes

  const timePressure = isDelay ? 'tight' : (plan as TransitPlan).time_pressure ?? 'normal'

  return {
    airportIata: iata,
    airportName: airport.name ?? iata,
    airportNameEn: 'name_en' in airport ? (airport as TransitPlan['transit_airport']).name_en : undefined,
    inboundFlight: plan.inbound_flight?.flight_iata ?? '--',
    outboundFlight: plan.outbound_flight?.flight_iata ?? '--',
    transitMinutes: transitMinutes ?? 0,
    timePressure,
    heroImageUrl: resolveHeroImage(iata),
  }
}

/* ── Steps ── */

export function mapStepsProps(plan: AnyPlan): StepsProps {
  const iata = plan.transit_airport.iata ?? 'UNK'

  if (isPlanDelay(plan)) {
    return {
      steps: [],
      rushSteps: (plan as DelayPlan).rush_steps ?? null,
      airportIata: iata,
    }
  }

  const tp = plan as TransitPlan
  return {
    steps: tp.steps ?? [],
    rushSteps: tp.rush_steps ?? null,
    airportIata: iata,
  }
}

/* ── Immigration ── */

export function mapImmigrationProps(plan: AnyPlan): ImmigrationProps | null {
  if (isPlanDelay(plan)) return null

  const tp = plan as TransitPlan
  const imm = tp.immigration
  const visa = tp.visa_check

  return {
    required: imm?.required ?? null,
    reason: imm?.reason ?? '',
    visa: visa
      ? {
          verdict: visa.verdict ?? 'unknown',
          summary: visa.summary ?? '',
          conditions: visa.conditions ?? null,
          confidence: visa.confidence ?? 'low',
          disclaimer: visa.disclaimer ?? '',
        }
      : null,
  }
}

/* ── Baggage ── */

export function mapBaggageProps(plan: AnyPlan): BaggageProps | null {
  if (isPlanDelay(plan)) return null

  const tp = plan as TransitPlan
  const bag = tp.baggage_decision
  if (!bag) return null

  return {
    verdict: bag.verdict ?? 'unknown',
    reason: bag.reason ?? '',
    judgmentLevel: bag.judgment_level ?? 1,
    howToConfirm: bag.how_to_confirm ?? '',
    tagDestination: bag.tag_destination ?? null,
    isInterline: bag.is_interline ?? null,
  }
}

/* ── Terminal ── */

export function mapTerminalProps(plan: AnyPlan): TerminalProps | null {
  if (isPlanDelay(plan)) return null

  const tp = plan as TransitPlan
  if (tp.transit_airport.has_single_terminal) return null

  const mapping = tp.concourse_mapping

  return {
    needsChange: tp.needs_terminal_change ?? false,
    fromConcourse: mapping?.concourse ?? null,
    toConcourse: tp.outbound_flight?.departure_gate
      ? extractConcourse(tp.outbound_flight.departure_gate)
      : null,
    gateNumber: mapping?.gate_number ?? null,
  }
}

/** Extract concourse letter from a gate string like "B12" -> "B" */
function extractConcourse(gate: string): string | null {
  const match = gate.match(/^([A-Z])/i)
  return match ? match[1].toUpperCase() : null
}

/* ── Bottom Bar ── */

export function mapBottomBarProps(plan: AnyPlan): BottomBarProps {
  if (isPlanDelay(plan)) {
    const dp = plan as DelayPlan
    return {
      airlineHotline: null,
      airportInfoDesk: null,
      freeWifi: null,
      shareUrl: dp.share_url ?? null,
    }
  }

  const tp = plan as TransitPlan
  return {
    airlineHotline: tp.airline_hotline ?? null,
    airportInfoDesk: tp.airport_info_desk ?? null,
    freeWifi: tp.free_wifi ?? null,
    shareUrl: tp.share_url ?? null,
  }
}

/* ── Source Badge ── */

const SOURCE_BADGE_MAP: Record<string, SourceBadgeVariant> = {
  rule: 'rule',
  experience: 'experience',
}

export function getSourceBadgeType(sourceType: SourceType | string | null | undefined): SourceBadgeVariant {
  if (!sourceType) return 'unknown'
  return SOURCE_BADGE_MAP[sourceType] ?? 'unknown'
}
