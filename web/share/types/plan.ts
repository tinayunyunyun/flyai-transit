export type SourceType = 'rule' | 'experience' | 'unknown'
export type TimePressure = 'relaxed' | 'normal' | 'tight'
export type QueueLevel = 'low' | 'medium' | 'high'
export type BaggageVerdict = 'likely_through' | 'recheck_required' | 'unknown'
export type VisaVerdict = 'twov_eligible' | 'required' | 'not_required' | 'unknown'
export type DelayVerdict = 'can_make_it' | 'unlikely' | 'impossible' | 'cancelled'

export interface SourceFields {
  source_type: SourceType
  source_url: string | null
  fetched_at: string | null
}

export interface TransitAirport extends SourceFields {
  iata: string
  name: string
  name_en?: string
  has_single_terminal: boolean
  concourses: string[] | null
  mct_international_minutes: number | null
  baggage_note: string | null
}

export interface FlightInfo extends SourceFields {
  flight_iata: string
  airline_iata: string
  airline_name?: string
  departure_iata: string
  arrival_iata: string
  departure_gate?: string | null
  arrival_gate?: string | null
  status: string
  delay_minutes?: number | null
}

export interface ImmigrationInfo extends SourceFields {
  required: boolean | null
  reason: string
}

export interface BaggageDecision extends SourceFields {
  verdict: BaggageVerdict
  reason: string
  judgment_level: 1 | 2 | 3
  how_to_confirm: string
  tag_destination: string | null
  is_interline: boolean | null
}

export interface VisaCheck extends SourceFields {
  verdict: VisaVerdict
  summary: string
  conditions?: string[] | null
  confidence: string
  disclaimer: string
}

export interface MCTInfo extends SourceFields {
  mct_minutes: number | null
  actual_need_minutes: number
  transit_duration_minutes: number
  buffer_minutes: number
  time_pressure: TimePressure
}

export interface Step extends SourceFields {
  step_number: number
  title: string
  description: string
  estimated_minutes: number
  follow_signs?: string
  common_mistake?: string
  needs?: string[]
  image_key?: string
}

export interface QueueInfo extends SourceFields {
  checkpoint: string
  level?: QueueLevel | null
  wait_minutes?: number | null
  signal_type: string
  summary: string
}

export interface ConcourseMapping {
  gate: string
  concourse: string | null
  gate_number: number | null
  is_range: boolean
}

export interface CardConfig {
  card_type: string
  title: string
  visible: boolean
  data: Record<string, unknown>
}

export interface RequestMeta {
  nationality: string
  same_pnr: boolean
  has_checked_baggage: boolean
  final_destination_iata: string | null
}

export interface TransitPlan extends SourceFields {
  plan_id: string
  created_at: string
  expires_at: string
  transit_airport: TransitAirport
  inbound_flight: FlightInfo
  outbound_flight: FlightInfo
  transit_duration_minutes: number
  immigration: ImmigrationInfo
  baggage_decision: BaggageDecision
  visa_check: VisaCheck
  needs_terminal_change: boolean
  time_pressure: TimePressure
  mct: MCTInfo
  steps: Step[]
  rush_steps?: RushStep[] | null
  queues: QueueInfo[]
  concourse_mapping: ConcourseMapping
  cards: CardConfig[]
  queue_data_available?: boolean
  airline_hotline?: string | null
  airport_info_desk?: string | null
  free_wifi?: string | null
  share_url?: string | null
  request_meta?: RequestMeta | null
}

export interface AlternativeFlight extends SourceFields {
  flight_iata: string
  airline_name?: string | null
  scheduled_departure?: string | null
  scheduled_arrival?: string | null
  arrival_iata?: string | null
  gate?: string | null
  same_airline: boolean
  rebooking_note: string
}

export interface RushStep extends SourceFields {
  step_number: number
  title: string
  description: string
  estimated_minutes: number
  image_key?: string
}

export interface LivePosition {
  latitude: number
  longitude: number
  altitude: number
  speed_horizontal: number
  is_ground: boolean
}

export interface DelayPlan extends SourceFields {
  plan_id: string
  created_at: string
  expires_at: string
  transit_airport: Pick<TransitAirport, 'iata' | 'name' | 'source_type' | 'source_url' | 'fetched_at'>
  inbound_flight: FlightInfo
  outbound_flight: FlightInfo
  delay_minutes: number
  original_transit_minutes: number
  remaining_transit_minutes: number
  verdict: DelayVerdict
  mct_minutes: number
  actual_need_minutes: number
  rush_steps?: RushStep[] | null
  alternative_flights?: AlternativeFlight[] | null
  live_position?: LivePosition
  cards: CardConfig[]
  share_url: string
}

export type AnyPlan = TransitPlan | DelayPlan

export function isTransitPlan(plan: AnyPlan): plan is TransitPlan {
  return 'steps' in plan && 'mct' in plan
}

export function isDelayPlan(plan: AnyPlan): plan is DelayPlan {
  return 'delay_minutes' in plan && 'rush_steps' in plan
}

/* ── Section Component Props ── */

export type SourceBadgeVariant = 'rule' | 'experience' | 'unknown'

export interface HeroProps {
  airportIata: string
  airportName: string
  airportNameEn?: string
  inboundFlight: string
  outboundFlight: string
  transitMinutes: number
  timePressure: TimePressure
  heroImageUrl: string
}

export interface StepsProps {
  steps: Step[]
  rushSteps?: RushStep[] | null
  airportIata: string
}

export interface ImmigrationProps {
  required: boolean | null
  reason: string
  visa: {
    verdict: VisaVerdict
    summary: string
    conditions: string[] | null
    confidence: string
    disclaimer: string
  } | null
}

export interface BaggageProps {
  verdict: BaggageVerdict
  reason: string
  judgmentLevel: 1 | 2 | 3
  howToConfirm: string
  tagDestination: string | null
  isInterline: boolean | null
}

export interface TerminalProps {
  needsChange: boolean
  fromConcourse: string | null
  toConcourse: string | null
  gateNumber: number | null
}

export interface BottomBarProps {
  airlineHotline: string | null
  airportInfoDesk: string | null
  freeWifi: string | null
  shareUrl: string | null
}
