'use client'

import { useState, useEffect, useRef } from 'react'
import { motion, useReducedMotion } from 'framer-motion'
import type { DelayPlan, RushStep } from '@/types/plan'
import SourceBadge from '../SourceBadge'
import AlternativeFlightList from '../AlternativeFlightList'

interface DelayEmergencyCardProps {
  plan: DelayPlan
}

const VERDICT_CONFIG = {
  can_make_it: {
    icon: '⚡',
    label: '赶得上',
    sub: '保持冷静，快速通关',
    bg: 'from-amber-50 to-orange-50',
    border: 'border-amber-300',
    textColor: 'text-amber-700',
    pulseColor: 'rgba(251,191,36,0.4)',
  },
  unlikely: {
    icon: '🏃',
    label: '非常紧张',
    sub: '必须加快，每分钟都重要',
    bg: 'from-orange-50 to-red-50',
    border: 'border-orange-400',
    textColor: 'text-orange-700',
    pulseColor: 'rgba(249,115,22,0.4)',
  },
  impossible: {
    icon: '❌',
    label: '赶不上了',
    sub: '请立即联系航司办理改签',
    bg: 'from-red-50 to-rose-50',
    border: 'border-red-400',
    textColor: 'text-red-700',
    pulseColor: 'rgba(220,38,38,0.4)',
  },
  cancelled: {
    icon: '🚫',
    label: '航班取消',
    sub: '请前往航司柜台办理改签或退票',
    bg: 'from-red-100 to-rose-100',
    border: 'border-red-500',
    textColor: 'text-red-800',
    pulseColor: 'rgba(220,38,38,0.5)',
  },
}

function RushStepItem({ step, index }: { step: RushStep; index: number }) {
  const shouldReduceMotion = useReducedMotion()
  return (
    <motion.div
      initial={shouldReduceMotion ? false : { opacity: 0, x: -12 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: index * 0.1 + 0.2, duration: 0.35 }}
      className="flex items-start gap-3 p-3 rounded-xl bg-white border border-gray-100"
    >
      <div className="flex-shrink-0 w-6 h-6 rounded-full bg-red-500 text-white text-xs font-bold flex items-center justify-center">
        {step.step_number}
      </div>
      <div className="flex-1 min-w-0">
        <div className="text-sm font-semibold text-gray-800">{step.title}</div>
        <div className="text-xs text-gray-500 mt-0.5 leading-relaxed">{step.description}</div>
        <div className="flex items-center gap-1.5 mt-1.5">
          <svg className="w-3 h-3 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <span className="text-xs text-gray-400">约 {step.estimated_minutes} 分钟</span>
          <SourceBadge variant={step.source_type} />
        </div>
      </div>
    </motion.div>
  )
}

function Countdown({ remainingMinutes }: { remainingMinutes: number }) {
  const [secs, setSecs] = useState(remainingMinutes * 60)
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null)

  useEffect(() => {
    intervalRef.current = setInterval(() => {
      setSecs((s) => Math.max(0, s - 1))
    }, 1000)
    return () => { if (intervalRef.current) clearInterval(intervalRef.current) }
  }, [])

  const hours = Math.floor(secs / 3600)
  const mins = Math.floor((secs % 3600) / 60)
  const ss = secs % 60

  return (
    <div className="flex items-baseline gap-1 font-mono tabular-nums">
      {hours > 0 && (
        <>
          <span className="text-3xl font-bold">{String(hours).padStart(2, '0')}</span>
          <span className="text-lg text-gray-400">h</span>
        </>
      )}
      <span className="text-3xl font-bold">{String(mins).padStart(2, '0')}</span>
      <span className="text-lg text-gray-400">m</span>
      <span className="text-3xl font-bold">{String(ss).padStart(2, '0')}</span>
      <span className="text-lg text-gray-400">s</span>
    </div>
  )
}

export default function DelayEmergencyCard({ plan }: DelayEmergencyCardProps) {
  const shouldReduceMotion = useReducedMotion()
  const [showAlternatives, setShowAlternatives] = useState(false)
  const cfg = VERDICT_CONFIG[plan.verdict] ?? VERDICT_CONFIG.unlikely
  const isImpossible = plan.verdict === 'impossible'
  const hasRushSteps = Array.isArray(plan.rush_steps) && plan.rush_steps.length > 0
  const remainingPositive = plan.remaining_transit_minutes > 0

  return (
    <div className="col-span-full space-y-4">
      {/* Main emergency card */}
      <motion.div
        className={`card overflow-visible bg-gradient-to-br ${cfg.bg} border-2 ${cfg.border}`}
        animate={
          shouldReduceMotion
            ? undefined
            : {
                boxShadow: [
                  `0 0 0 0 ${cfg.pulseColor}`,
                  `0 0 0 12px ${cfg.pulseColor.replace('0.4', '0')}`,
                ],
              }
        }
        transition={{ repeat: Infinity, duration: 1.8, ease: 'easeOut' }}
      >
        <div className="p-5">
          {/* Header */}
          <div className="flex items-start justify-between mb-4">
            <div className="flex items-center gap-2">
              <span className="text-2xl">{cfg.icon}</span>
              <div>
                <div className="text-xs text-gray-500 font-medium uppercase tracking-wider">延误应急</div>
                <div className={`text-xl font-bold ${cfg.textColor}`}>{cfg.label}</div>
              </div>
            </div>
            <SourceBadge variant={plan.source_type} />
          </div>

          <p className="text-sm text-gray-600 mb-4">{cfg.sub}</p>

          {/* Stats grid */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-4">
            <div className="p-3 rounded-xl bg-white border border-gray-100 text-center">
              <div className="text-xs text-gray-400 mb-1">延误时间</div>
              <div className="text-xl font-bold text-red-600">{plan.delay_minutes}m</div>
            </div>
            <div className="p-3 rounded-xl bg-white border border-gray-100 text-center">
              <div className="text-xs text-gray-400 mb-1">剩余时间</div>
              <div className={`text-xl font-bold ${cfg.textColor}`}>{plan.remaining_transit_minutes}m</div>
            </div>
            <div className="p-3 rounded-xl bg-white border border-gray-100 text-center">
              <div className="text-xs text-gray-400 mb-1">MCT 要求</div>
              <div className="text-xl font-bold text-gray-700">{plan.mct_minutes}m</div>
            </div>
            <div className="p-3 rounded-xl bg-white border border-gray-100 text-center">
              <div className="text-xs text-gray-400 mb-1">实际所需</div>
              <div className="text-xl font-bold text-gray-700">{plan.actual_need_minutes}m</div>
            </div>
          </div>

          {/* Countdown */}
          <div className="flex flex-col items-center py-4 px-4 rounded-xl bg-white border border-gray-100 mb-4">
            <div className="text-xs text-gray-400 mb-2 font-medium uppercase tracking-wider">剩余转机时间</div>
            {remainingPositive ? (
              shouldReduceMotion ? (
                <div className={`text-3xl font-bold font-mono ${cfg.textColor}`}>
                  {plan.remaining_transit_minutes}m
                </div>
              ) : (
                <div className={cfg.textColor}>
                  <Countdown remainingMinutes={plan.remaining_transit_minutes} />
                </div>
              )
            ) : (
              <div className="text-3xl font-bold font-mono text-red-700">已超时</div>
            )}
          </div>

          {/* Rush steps or rebooking info */}
          {hasRushSteps ? (
            <div className="space-y-2">
              <div className="text-sm font-semibold text-gray-700 mb-1">紧急操作步骤</div>
              {plan.rush_steps!.map((step, i) => (
                <RushStepItem key={step.step_number} step={step} index={i} />
              ))}
            </div>
          ) : isImpossible ? (
            <div className="p-4 rounded-xl bg-white border border-red-200 text-center">
              <div className="text-sm font-semibold text-red-700 mb-2">请前往航司柜台办理改签</div>
              <div className="text-xs text-gray-500">
                携带护照和登机牌，前往最近的 {plan.outbound_flight.airline_name ?? plan.outbound_flight.airline_iata} 柜台寻求协助
              </div>
            </div>
          ) : null}
        </div>
      </motion.div>

      {/* Alternative flights */}
      {plan.alternative_flights && plan.alternative_flights.length > 0 && (
        <div className="card p-5">
          <button
            onClick={() => setShowAlternatives((v) => !v)}
            className="w-full flex items-center justify-between"
          >
            <div className="flex items-center gap-2">
              <span className="text-base">✈️</span>
              <h3 className="text-base font-semibold text-gray-900">备选航班</h3>
              <span className="text-xs font-medium text-gray-500 bg-gray-100 px-2 py-0.5 rounded-full">
                {plan.alternative_flights.length} 个选项
              </span>
            </div>
            <motion.svg
              animate={{ rotate: showAlternatives ? 180 : 0 }}
              transition={shouldReduceMotion ? { duration: 0 } : { duration: 0.25 }}
              className="w-4 h-4 text-gray-400"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
            </motion.svg>
          </button>

          {showAlternatives && (
            <motion.div
              initial={shouldReduceMotion ? false : { opacity: 0, y: -8 }}
              animate={{ opacity: 1, y: 0 }}
              className="mt-4"
            >
              <AlternativeFlightList
                flights={plan.alternative_flights}
                targetIata={plan.outbound_flight.arrival_iata}
              />
            </motion.div>
          )}
          {!showAlternatives && (
            <p className="mt-2 text-xs text-gray-400">点击展开查看备选航班和改签建议</p>
          )}
        </div>
      )}
    </div>
  )
}
