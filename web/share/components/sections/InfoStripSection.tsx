'use client'

import type { TransitPlan, DelayPlan, RequestMeta } from '@/types/plan'

export interface InfoCard {
  icon: string
  title: string
  items: string[]
  warning?: boolean
}

interface InfoStripSectionProps {
  cards: InfoCard[]
  requestMeta?: RequestMeta | null
}

const NATIONALITY_LABELS: Record<string, string> = {
  CN: '中国护照', HK: '香港居民证', TW: '台湾护照', US: '美国护照',
  GB: '英国护照', JP: '日本护照', KR: '韩国护照', SG: '新加坡护照',
}

function buildMetaText(meta: RequestMeta): string {
  const nat = NATIONALITY_LABELS[meta.nationality] ?? meta.nationality
  const pnr = meta.same_pnr ? '同订单' : '分开出票'
  const bag = meta.has_checked_baggage ? '有托运' : '无托运'
  const dest = meta.final_destination_iata ? `终点 ${meta.final_destination_iata}` : null
  const parts = [nat, pnr, bag, ...(dest ? [dest] : [])]
  return `按 ${parts.join(' · ')} 判断 · 如有不同请重跑`
}

/** V4 info strip — overlaps hero with margin-top:-190px, 4–5 frosted cards */
export default function InfoStripSection({ cards, requestMeta }: InfoStripSectionProps) {
  if (!cards || cards.length === 0) return null
  return (
    <div className="info-strip">
      {requestMeta && (
        <p style={{
          fontSize: '11px',
          color: 'rgba(255,255,255,0.55)',
          textAlign: 'center',
          margin: '0 0 8px',
          letterSpacing: '0.02em',
        }}>
          {buildMetaText(requestMeta)}
        </p>
      )}
      <div className="info-strip__track">
        {cards.map((card, i) => (
          <div
            className={`info-card${card.warning ? ' info-card--warning' : ''}`}
            key={i}
          >
            <div className="info-card__icon">{card.icon}</div>
            <div className="info-card__title">{card.title}</div>
            <ul className="info-card__items">
              {card.items.map((item, j) => (
                <li className="info-card__item" key={j}>{item}</li>
              ))}
            </ul>
          </div>
        ))}
      </div>
    </div>
  )
}

/** Build transit mode info cards (4 cards per V4 demo) */
export function buildTransitInfoCards(plan: TransitPlan): InfoCard[] {
  const mctMinutes = plan.mct?.mct_minutes ?? 60
  const transitMin = plan.transit_duration_minutes
  const hours = Math.floor(transitMin / 60)
  const mins = transitMin % 60
  const totalLabel = mins > 0 ? `总时长 ${hours} 小时 ${mins} 分` : `总时长 ${hours} 小时`
  const pressureLabel = plan.time_pressure === 'relaxed'
    ? '时间充裕'
    : plan.time_pressure === 'tight' ? '时间紧张' : '时间正常'

  const immigrationItems: string[] = []
  if (plan.immigration?.required === false) {
    immigrationItems.push('无需入境，走内部通道')
  } else if (plan.immigration?.required === true) {
    immigrationItems.push('需要入境')
  } else {
    immigrationItems.push('建议向工作人员确认')
  }
  if (plan.visa_check?.summary?.includes('96') || plan.visa_check?.verdict === 'twov_eligible') {
    immigrationItems.push('96 小时过境免签')
  }
  immigrationItems.push('无需提前办签证')

  const baggage = plan.baggage_decision
  const tagDest = baggage?.tag_destination ?? plan.outbound_flight.arrival_iata
  const baggageItems = baggage?.verdict === 'likely_through'
    ? ['无需重新值机', '联程票行李自动送达', `行李小票终点 ${tagDest}`]
    : baggage?.verdict === 'recheck_required'
      ? ['需要重新值机', '行李需取出重托', '详见值机托运指引']
      : ['请向值机柜台确认', '查看行李小票', '详见值机托运指引']

  const throughItems = baggage?.verdict === 'likely_through' && tagDest
    ? [`已确认直挂 ${tagDest}`, '无需取出重新托运', '查看行李小票确认']
    : baggage?.verdict === 'recheck_required'
      ? ['需重新托运', '请在行李转盘取出', '详见值机托运指引']
      : ['请查看行李小票', '或向值机柜台确认', '详见值机托运指引']

  return [
    {
      icon: '⏱',
      title: '转机时间',
      items: [totalLabel, `最少需 ${mctMinutes} 分钟`, pressureLabel],
    },
    {
      icon: '🛂',
      title: '出入境',
      items: immigrationItems.slice(0, 3),
    },
    {
      icon: '🧳',
      title: '值机托运',
      items: baggageItems,
    },
    {
      icon: '✈',
      title: '行李直挂',
      items: throughItems,
    },
  ]
}

/** Build delay mode info cards (5 cards per V4 demo, first 2 are warning) */
export function buildDelayInfoCards(plan: DelayPlan): InfoCard[] {
  const mctMinutes = plan.mct_minutes ?? 60
  const remaining = plan.remaining_transit_minutes
  const delayMin = plan.delay_minutes
  const original = plan.original_transit_minutes
  const rushSteps = plan.rush_steps ?? []
  const totalRushMin = rushSteps.reduce((s, r) => s + (r.estimated_minutes ?? 0), 0)

  const timePressure =
    remaining < mctMinutes ? '时间紧张' : remaining < mctMinutes * 1.3 ? '时间偏紧张' : '时间尚可'

  const arrivalGate = plan.inbound_flight.arrival_gate ?? '?'
  const departureGate = plan.outbound_flight.departure_gate ?? '?'

  const alt = plan.alternative_flights ?? []
  const sameAirlineCount = alt.filter(f => f.same_airline).length

  return [
    {
      icon: '⏱',
      title: '转机时间',
      items: [`剩余 ${remaining} 分钟`, `最少需 ${mctMinutes} 分钟`, timePressure],
      warning: true,
    },
    {
      icon: '⚠',
      title: '延误时长',
      items: [
        `航班延误 ${delayMin} 分钟`,
        `原转机时间 ${original} 分钟`,
        `压缩后仅 ${remaining} 分钟`,
      ],
      warning: true,
    },
    {
      icon: '🗺',
      title: '登机口',
      items: [`到达 ${arrivalGate} → 出发 ${departureGate}`, '需快速步行前往', '步行约 12 分钟'],
    },
    {
      icon: '🧳',
      title: '加急步骤',
      items: [
        `共 ${rushSteps.length} 步加急流程`,
        totalRushMin > 0 ? `预计 ${totalRushMin} 分钟` : '省时优先',
        '省去非必要等待',
      ],
    },
    {
      icon: '✈',
      title: '备选航班',
      items: [
        `${alt.length} 个备选航班`,
        `${sameAirlineCount} 个同航司`,
        '随时可改签',
      ],
    },
  ]
}
