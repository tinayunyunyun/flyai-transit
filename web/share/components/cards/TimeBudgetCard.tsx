'use client'

import { useRef } from 'react'
import { motion, useInView, useReducedMotion } from 'framer-motion'
import type { MCTInfo } from '@/types/plan'
import SourceBadge from '../SourceBadge'

interface TimeBudgetCardProps {
  mct: MCTInfo
  transitDurationMinutes: number
  remainingMinutes?: number
}

interface BarRowProps {
  label: string
  value: string
  pct: number
  colorClass: string
  show: boolean
  reduced: boolean
  delay: number
  badge?: React.ReactNode
  valueGreen?: boolean
}

function BarRow({ label, value, pct, colorClass, show, reduced, delay, badge, valueGreen }: BarRowProps) {
  return (
    <div className="mb-3.5 last:mb-0">
      <div className="flex justify-between items-baseline mb-1.5">
        <span className="text-ts-base text-ink-2 font-medium flex items-center gap-1.5">
          {label}
          {badge}
        </span>
        <span className={`font-mono text-ts-base font-semibold ${valueGreen ? 'text-sage' : 'text-ink'}`}>{value}</span>
      </div>
      <div className="h-2 bg-bg-warm rounded-[1px] overflow-hidden">
        <motion.div
          className={`h-full rounded-[1px] ${colorClass}`}
          initial={{ width: '0%' }}
          animate={show ? { width: `${pct}%` } : undefined}
          transition={{ delay: reduced ? 0 : delay, duration: reduced ? 0 : 1, ease: [0.22, 1, 0.36, 1] }}
        />
      </div>
    </div>
  )
}

export default function TimeBudgetCard({ mct, transitDurationMinutes, remainingMinutes }: TimeBudgetCardProps) {
  const ref = useRef<HTMLDivElement>(null)
  const inView = useInView(ref, { once: true, margin: '-30px' })
  const reduced = !!useReducedMotion()
  const show = reduced || inView

  const maxMins = transitDurationMinutes

  return (
    <motion.div
      ref={ref}
      initial={reduced ? false : { opacity: 0, y: 32 }}
      animate={show ? { opacity: 1, y: 0 } : undefined}
      transition={{ duration: 0.65, ease: [0.16, 1, 0.3, 1] }}
      className="bg-bg-card p-5 border-t-[3px] border-gold-bright rounded-b-sm shadow-[0_1px_4px_rgba(26,23,21,0.04)] hover:shadow-[0_4px_16px_rgba(26,23,21,0.07)] transition-shadow"
    >
      <div className="flex justify-between items-baseline mb-2.5">
        <span className="font-body text-ts-base font-medium uppercase tracking-wider text-ink-3">时间预算</span>
        <span className="font-mono text-ts-xs text-sage">{transitDurationMinutes} min 转机（含延误调整）</span>
      </div>

      <BarRow
        label="总转机时间"
        value={`${transitDurationMinutes} min`}
        pct={100}
        colorClass="bg-ink"
        show={show}
        reduced={reduced}
        delay={0.2}
      />
      <BarRow
        label="MCT 最短中转"
        value={`${mct.mct_minutes} min`}
        pct={((mct.mct_minutes ?? 0) / maxMins) * 100}
        colorClass="bg-sky"
        show={show}
        reduced={reduced}
        delay={0.3}
        badge={
          <span className="font-mono text-[9px] px-1.5 py-0.5 bg-bg-warm text-ink-3 tracking-wider">REF</span>
        }
      />
      <BarRow
        label="实际所需时间"
        value={`${mct.actual_need_minutes} min`}
        pct={(mct.actual_need_minutes / maxMins) * 100}
        colorClass="bg-gradient-to-r from-gold to-gold-bright"
        show={show}
        reduced={reduced}
        delay={0.4}
      />
      <BarRow
        label="缓冲时间"
        value={`+${mct.buffer_minutes} min`}
        pct={(mct.buffer_minutes / maxMins) * 100}
        colorClass="bg-sage"
        show={show}
        reduced={reduced}
        delay={0.5}
        valueGreen
      />

      {remainingMinutes !== undefined && (
        <BarRow
          label="延误后剩余时间"
          value={`${remainingMinutes} min`}
          pct={(remainingMinutes / maxMins) * 100}
          colorClass="bg-amber"
          show={show}
          reduced={reduced}
          delay={0.6}
        />
      )}

      {/* Summary note */}
      <p className="text-[13px] text-ink-3 mt-4 leading-relaxed pl-3.5 border-l-2 border-gold-pale">
        MCT {mct.mct_minutes} 分钟 · 实际需 {mct.actual_need_minutes} 分钟 · 缓冲 {mct.buffer_minutes} 分钟。充裕的转机时间，可悠闲探索免税店、享用美食或在休息室小憩。
      </p>

      <p className="text-ts-xs italic text-ink-4 text-right mt-3">
        <SourceBadge variant={mct.source_type} className="mr-1" />
        via dohahamadairport.com + FlyAI 智能计算
      </p>
    </motion.div>
  )
}
