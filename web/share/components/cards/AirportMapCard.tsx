'use client'

import { useRef, useEffect, useState } from 'react'
import { motion, useInView, useReducedMotion } from 'framer-motion'
import type { TransitPlan } from '@/types/plan'

interface AirportMapCardProps {
  plan: TransitPlan
}

function DohMapSvg({ plan }: { plan: TransitPlan }) {
  const pathRef = useRef<SVGPathElement>(null)
  const containerRef = useRef<HTMLDivElement>(null)
  const inView = useInView(containerRef, { once: true, margin: '-30px' })
  const reduced = !!useReducedMotion()
  const [pathLen, setPathLen] = useState(0)

  useEffect(() => {
    if (pathRef.current) {
      setPathLen(pathRef.current.getTotalLength())
    }
  }, [])

  const show = reduced || inView

  return (
    <div ref={containerRef}>
      <svg className="w-full max-w-[380px]" viewBox="0 0 380 300" role="img" aria-label={`${plan.transit_airport.name}航站楼地图`}>
        <ellipse cx="175" cy="155" rx="145" ry="112" fill="var(--bg-warm)" stroke="var(--div)" strokeWidth="1.5" />
        <line x1="175" y1="155" x2="90" y2="72" stroke="var(--div)" strokeWidth="8" strokeLinecap="round" />
        <line x1="175" y1="155" x2="250" y2="72" stroke="var(--div)" strokeWidth="8" strokeLinecap="round" />
        <line x1="175" y1="155" x2="315" y2="155" stroke="var(--div)" strokeWidth="8" strokeLinecap="round" />
        <line x1="175" y1="155" x2="255" y2="232" stroke="var(--div)" strokeWidth="8" strokeLinecap="round" />
        <line x1="175" y1="155" x2="85" y2="232" stroke="var(--div)" strokeWidth="8" strokeLinecap="round" />
        <circle cx="175" cy="155" r="16" fill="var(--gold-pale)" stroke="var(--gold)" strokeWidth="1.5" />
        <text x="175" y="159" textAnchor="middle" fill="var(--gold)" fontSize="8" fontWeight="700" fontFamily="var(--fm)">SEC</text>
        <path ref={pathRef} d="M 90 90 L 110 118 L 175 155 L 220 198 L 255 218" fill="none" stroke="var(--gold)" strokeWidth="2.5" strokeLinecap="round" strokeDasharray={reduced ? 'none' : `${pathLen}`} strokeDashoffset={reduced ? '0' : (show ? '0' : `${pathLen}`)} style={{ transition: reduced ? 'none' : 'stroke-dashoffset 1.5s cubic-bezier(0.22,1,0.36,1)' }} />
        <circle cx="90" cy="72" r="16" fill="#E8F0FA" stroke="#3D6494" strokeWidth="2" />
        <text x="90" y="76" textAnchor="middle" fill="#1D4ED8" fontSize="12" fontWeight="700">C</text>
        <text x="90" y="55" textAnchor="middle" fill="#3D6494" fontSize="9" fontWeight="600">{plan.inbound_flight.arrival_gate ?? 'C'} 到达</text>
        <circle cx="250" cy="72" r="16" fill="var(--bg)" stroke="var(--div)" strokeWidth="1.5" />
        <text x="250" y="76" textAnchor="middle" fill="var(--ink-3)" fontSize="12" fontWeight="700">D</text>
        <circle cx="315" cy="155" r="16" fill="var(--bg)" stroke="var(--div)" strokeWidth="1.5" />
        <text x="315" y="159" textAnchor="middle" fill="var(--ink-3)" fontSize="12" fontWeight="700">E</text>
        <circle cx="255" cy="232" r="16" fill="var(--sage-bg)" stroke="var(--sage)" strokeWidth="2" />
        <text x="255" y="236" textAnchor="middle" fill="var(--sage)" fontSize="12" fontWeight="700">B</text>
        <text x="255" y="254" textAnchor="middle" fill="var(--sage)" fontSize="9" fontWeight="600">{plan.outbound_flight.departure_gate ?? 'B'} 出发</text>
        <circle cx="85" cy="232" r="16" fill="var(--bg)" stroke="var(--div)" strokeWidth="1.5" />
        <text x="85" y="236" textAnchor="middle" fill="var(--ink-3)" fontSize="12" fontWeight="700">A</text>
        <text x="175" y="290" textAnchor="middle" fill="var(--ink-4)" fontSize="10" fontWeight="500">{plan.transit_airport.name_en ?? plan.transit_airport.name} · {plan.transit_airport.iata}</text>
      </svg>
    </div>
  )
}

function GenericMapFallback({ plan }: { plan: TransitPlan }) {
  return (
    <div className="text-center py-8 px-6 bg-bg-warm rounded-sm border border-div">
      <div className="text-2xl mb-3">🗺️</div>
      <p className="text-ts-base text-ink-2 mb-2">
        {plan.transit_airport.name} ({plan.transit_airport.iata}) 航站楼地图
      </p>
      <p className="text-ts-sm text-ink-4">
        请查看机场官方网站获取详细航站楼地图
      </p>
      {plan.inbound_flight.arrival_gate && plan.outbound_flight.departure_gate && (
        <p className="text-ts-base text-ink-2 mt-3">
          到达 <span className="font-mono font-bold">{plan.inbound_flight.arrival_gate}</span>
          {' → '}
          出发 <span className="font-mono font-bold">{plan.outbound_flight.departure_gate}</span>
        </p>
      )}
    </div>
  )
}

export default function AirportMapCard({ plan }: AirportMapCardProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const inView = useInView(containerRef, { once: true, margin: '-30px' })
  const reduced = !!useReducedMotion()
  const show = reduced || inView
  const isDoh = plan.transit_airport.iata === 'DOH'
  const concourses = plan.transit_airport.concourses

  return (
    <motion.div
      ref={containerRef}
      initial={reduced ? false : { opacity: 0, y: 32 }}
      animate={show ? { opacity: 1, y: 0 } : undefined}
      transition={{ duration: 0.65, ease: [0.16, 1, 0.3, 1] }}
      className="flex flex-col items-center gap-3.5 py-6"
    >
      {isDoh ? <DohMapSvg plan={plan} /> : <GenericMapFallback plan={plan} />}

      {isDoh && (
        <div className="flex gap-5 text-ts-sm text-ink-3">
          <span className="flex items-center gap-1">
            <span className="w-2.5 h-2.5 rounded-full inline-block bg-[#E8F0FA] border-2 border-sky" />
            到达
          </span>
          <span className="flex items-center gap-1">
            <span className="w-2.5 h-2.5 rounded-full inline-block bg-gold-pale border-2 border-gold" />
            安检
          </span>
          <span className="flex items-center gap-1">
            <span className="w-2.5 h-2.5 rounded-full inline-block bg-sage-bg border-2 border-sage" />
            出发
          </span>
        </div>
      )}

      {Array.isArray(concourses) && concourses.length > 0 && (
        <div className="w-full text-center text-ts-sm text-ink-4 bg-bg-warm py-2 px-4 rounded-sm">
          {plan.transit_airport.has_single_terminal ? '单航站楼 · 无需切换 · ' : ''}{concourses.length} Concourse ({concourses.join('–')})
        </div>
      )}
    </motion.div>
  )
}
