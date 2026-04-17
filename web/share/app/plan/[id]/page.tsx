import { notFound } from 'next/navigation'
import type { Metadata } from 'next'
import type { AnyPlan } from '@/types/plan'
import { isTransitPlan } from '@/types/plan'
import PlanView from './PlanView'

// API base URL — falls back to localhost in development
const API_BASE = process.env.FLYAI_TRANSIT_API_URL || 'http://localhost:8000'

// Mock data registry — used when API is unreachable or ID matches a known demo
const MOCK_IDS: Record<string, string> = {
  'doh-demo': 'plan_doh.json',
  'doh-delay-demo': 'plan_doh_delay.json',
  'sha-lhr-via-doh-demo': 'plan_qr871_qr015.json',
}

async function loadFromApi(id: string): Promise<AnyPlan | null> {
  try {
    const res = await fetch(`${API_BASE}/plan/${id}`, {
      next: { revalidate: 0 }, // always fresh for share pages
      signal: AbortSignal.timeout(5000),
    })
    if (!res.ok) return null
    return res.json() as Promise<AnyPlan>
  } catch {
    return null
  }
}

async function loadFromMock(id: string): Promise<AnyPlan | null> {
  const filename = MOCK_IDS[id]
  if (!filename) return null
  try {
    if (filename === 'plan_doh.json') {
      return (await import('@/mocks/plan_doh.json')).default as AnyPlan
    }
    if (filename === 'plan_doh_delay.json') {
      return (await import('@/mocks/plan_doh_delay.json')).default as AnyPlan
    }
    if (filename === 'plan_qr871_qr015.json') {
      return (await import('@/mocks/plan_qr871_qr015.json')).default as AnyPlan
    }
  } catch {
    return null
  }
  return null
}

/**
 * Load plan: try real API first, fall back to mock data.
 *
 * Priority:
 *   1. GET /plan/{id} from backend (real data, 24h TTL)
 *   2. Mock JSON (for demo IDs or when API is unreachable)
 */
async function loadPlan(id: string): Promise<AnyPlan | null> {
  // Try real API first (unless it's a known demo ID with no backend plan)
  const apiPlan = await loadFromApi(id)
  if (apiPlan) return apiPlan

  // Fall back to mock for known demo IDs
  return loadFromMock(id)
}

export async function generateMetadata({ params }: { params: { id: string } }): Promise<Metadata> {
  const plan = await loadPlan(params.id)
  if (!plan) return { title: '方案不存在 — FlyAI Transit' }
  const airport = plan.transit_airport.name
  const inbound = plan.inbound_flight.departure_iata
  const outbound = plan.outbound_flight.arrival_iata
  return {
    title: `${inbound} → ${airport} → ${outbound} 转机方案 — FlyAI Transit`,
    description: `FlyAI 智能转机助手 · ${airport} 转机指引`,
  }
}

export default async function PlanPage({ params }: { params: { id: string } }) {
  const plan = await loadPlan(params.id)
  if (!plan) notFound()

  return <PlanView plan={plan} planId={params.id} />
}

// Static params for known demo IDs — real plan IDs are dynamic
export function generateStaticParams() {
  return [{ id: 'doh-demo' }, { id: 'doh-delay-demo' }]
}
