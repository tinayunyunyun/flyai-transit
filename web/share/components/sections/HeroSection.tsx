'use client'

import type { HeroProps, TransitPlan, DelayPlan, RequestMeta } from '@/types/plan'
import { resolveAircraftImage, resolveHeroImage } from '@/lib/imageResolver'

interface HeroSectionProps {
  hero: HeroProps
  plan: TransitPlan | DelayPlan
  mode?: 'transit' | 'delay'
  delayPlan?: DelayPlan
}

const CLOUD_IMG = 'https://images.unsplash.com/photo-1737272147542-e135cb46eedf?w=1080&q=80'

/** IATA → Chinese city name (for hero title) */
const IATA_CITY_ZH: Record<string, string> = {
  PEK: '北京', PVG: '上海', SHA: '上海', CAN: '广州', SZX: '深圳', HKG: '香港',
  TPE: '台北', NRT: '东京', HND: '东京', ICN: '首尔', SIN: '新加坡',
  BKK: '曼谷', KUL: '吉隆坡', SGN: '胡志明', MNL: '马尼拉',
  DOH: '多哈', DXB: '迪拜', AUH: '阿布扎比', IST: '伊斯坦布尔',
  LHR: '伦敦', LGW: '伦敦', CDG: '巴黎', FRA: '法兰克福', AMS: '阿姆斯特丹',
  MAD: '马德里', FCO: '罗马', MUC: '慕尼黑', ZRH: '苏黎世', VIE: '维也纳',
  MXP: '米兰', SYD: '悉尼', MEL: '墨尔本', AKL: '奥克兰',
  LAX: '洛杉矶', SFO: '旧金山', JFK: '纽约', ORD: '芝加哥', YVR: '温哥华', YYZ: '多伦多',
}

function cityOrIata(iata: string | null | undefined): string {
  if (!iata) return '?'
  const up = iata.toUpperCase()
  return IATA_CITY_ZH[up] ?? up
}

/** Compress a long airport name like 哈马德国际机场 → 多哈机场 (prefer city + 机场). */
function shortAirportLabel(iata: string, fullName: string): string {
  const city = IATA_CITY_ZH[iata.toUpperCase()]
  if (city) return `${city}机场`
  // Fall back: if name ends with '国际机场', drop '国际'
  return fullName.replace(/国际机场$/, '机场')
}

/** V4 cinematic hero — background image + plane + clouds, title/divider/subtitle only */
export default function HeroSection({ hero, plan, mode = 'transit', delayPlan }: HeroSectionProps) {
  const iata = (hero.airportIata || 'DOH').toUpperCase()
  const depIata = plan.inbound_flight.departure_iata
  // Prefer outbound flight arrival_iata; fall back to request_meta.final_destination_iata
  const rawArrIata = plan.outbound_flight.arrival_iata
  const arrIata = (rawArrIata && rawArrIata !== '---')
    ? rawArrIata
    : ((plan as TransitPlan).request_meta?.final_destination_iata ?? rawArrIata)
  const airportName = hero.airportName
  const isDelay = mode === 'delay' && !!delayPlan
  const inboundFlight = plan.inbound_flight.flight_iata
  const outboundFlight = plan.outbound_flight.flight_iata

  // Title — prefer city names; keep line 2 compact (短 name + 机场中转指南 / 延误应急指引)
  const depCity = cityOrIata(depIata)
  const arrCity = cityOrIata(arrIata)
  const titleLead = `${depCity}飞${arrCity}`
  const titleTail = isDelay ? `${iata} 延误应急指引` : `${shortAirportLabel(iata, airportName)}中转指南`

  // Subtitle
  let subtitle: string
  if (isDelay && delayPlan) {
    subtitle = `${inboundFlight} 延误 ${delayPlan.delay_minutes} 分钟 · 剩余转机 ${delayPlan.remaining_transit_minutes} 分钟`
  } else {
    subtitle = `${inboundFlight}　${airportName}　${outboundFlight}`
  }

  const heroClass = isDelay ? 'hero hero--delay' : 'hero'
  const heroBg = resolveHeroImage(iata)

  return (
    <section className={heroClass} id="hero">
      {/* L1: Background image with slow zoom */}
      <div className="hero__bg" style={{ backgroundImage: `url('${heroBg}')` }} />
      {/* L2: Gradient overlay */}
      <div className="hero__overlay" />
      {/* L3: Film grain */}
      <div className="hero__grain" />

      {/* A350 plane (CSS animation) */}
      <div className="hero-plane">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={resolveAircraftImage()} alt="A350-900" />
      </div>

      {/* Cloud layers */}
      <div className="hero-clouds">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img className="hero-cloud-bottom" src={CLOUD_IMG} alt="" />
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img className="hero-cloud-top" src={CLOUD_IMG} alt="" />
      </div>

      {/* Content */}
      <div className="hero__content">
        <h1 className="hero__title">
          FLY<span className="accent">.</span>AI <span className="accent">·</span> {titleLead}
          <br />
          {titleTail}
        </h1>
        <div className="hero__divider" />
        <p className="hero__subtitle">{subtitle}</p>
      </div>
    </section>
  )
}
