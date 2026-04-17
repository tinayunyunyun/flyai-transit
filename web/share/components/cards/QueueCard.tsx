'use client'

import { useRef } from 'react'
import { motion, useInView, useReducedMotion } from 'framer-motion'
import type { QueueInfo } from '@/types/plan'
import SourceBadge from '../SourceBadge'

interface QueueCardProps {
  queues: QueueInfo[]
}

const CHECKPOINT_LABELS: Record<string, { icon: string; en: string }> = {
  security: { icon: '🔍', en: 'Security' },
  immigration: { icon: '🛂', en: 'Immigration' },
  customs: { icon: '🧳', en: 'Customs' },
  boarding: { icon: '✈️', en: 'Boarding' },
}

function FlipDigits({ value, show, reduced }: { value: number; show: boolean; reduced: boolean }) {
  const digits = String(value).split('')
  return (
    <span className="font-mono text-ts-2xl sm:text-ts-2xl font-bold text-gold leading-none inline-block" style={{ perspective: '400px' }}>
      {digits.map((d, i) => (
        <motion.span
          key={i}
          initial={reduced ? false : { opacity: 0, rotateX: -90 }}
          animate={show ? { opacity: 1, rotateX: 0 } : undefined}
          transition={{
            duration: 0.5,
            ease: [0.16, 1, 0.3, 1],
            delay: reduced ? 0 : i * 0.1,
          }}
          className="inline-block"
          style={{ transformOrigin: 'center bottom' }}
        >
          {d}
        </motion.span>
      ))}
    </span>
  )
}

export default function QueueCard({ queues }: QueueCardProps) {
  const ref = useRef<HTMLDivElement>(null)
  const inView = useInView(ref, { once: true, margin: '-30px' })
  const reduced = !!useReducedMotion()
  const show = reduced || inView

  return (
    <div ref={ref} className="flex flex-col gap-0.5">
      {queues.map((queue, i) => {
        const ckpt = CHECKPOINT_LABELS[queue.checkpoint] ?? { icon: '📍', en: queue.checkpoint }
        const hasMinutes = queue.wait_minutes != null
        const isZero = hasMinutes && queue.wait_minutes === 0
        const barPct = !hasMinutes || isZero ? 0 : Math.min((queue.wait_minutes! / 30) * 100, 100)

        return (
          <motion.div
            key={queue.checkpoint}
            initial={reduced ? false : { opacity: 0, y: 32 }}
            animate={show ? { opacity: 1, y: 0 } : undefined}
            transition={{ duration: 0.65, ease: [0.16, 1, 0.3, 1], delay: reduced ? 0 : i * 0.1 }}
            className="bg-bg-card p-5 border-t-[3px] border-gold rounded-b-sm shadow-[0_1px_4px_rgba(26,23,21,0.04)] hover:shadow-[0_4px_16px_rgba(26,23,21,0.07)] transition-shadow"
          >
            <div className="flex justify-between items-baseline mb-2.5">
              <span className="font-body text-ts-base font-medium uppercase tracking-wider text-ink-3">
                {ckpt.icon} {queue.checkpoint === 'security' ? '转机安检' : queue.checkpoint === 'immigration' ? '入境审查' : queue.checkpoint} {ckpt.en}
              </span>
              {hasMinutes ? (
                <div className="flex items-baseline gap-1">
                  <FlipDigits value={queue.wait_minutes!} show={show} reduced={reduced} />
                  <span className="text-ts-md font-normal text-ink-4 ml-1">min</span>
                </div>
              ) : (
                <span className="text-ts-base text-ink-4">{queue.level ?? '未知'}</span>
              )}
            </div>

            {/* Progress bar with shimmer */}
            {hasMinutes && !isZero && (
              <div className="mt-3.5">
                <div className="w-full h-2.5 bg-bg-warm border border-div-soft overflow-hidden rounded-[1px]">
                  <motion.div
                    className="h-full rounded-[1px]"
                    style={{
                      background: 'linear-gradient(90deg, var(--gold) 0%, #FFCC33 40%, #FFF5CC 50%, #FFCC33 60%, var(--gold) 100%)',
                      backgroundSize: '200% 100%',
                    }}
                    initial={{ width: 0 }}
                    animate={show ? {
                      width: `${barPct}%`,
                      backgroundPosition: ['200% 0', '-200% 0'],
                    } : undefined}
                    transition={{
                      width: { duration: reduced ? 0 : 1, ease: 'easeOut' },
                      backgroundPosition: { duration: 2.5, ease: 'easeInOut', repeat: Infinity, delay: 1 },
                    }}
                  />
                </div>
                <div className="flex justify-between mt-1 font-mono text-ts-xs text-ink-4">
                  <span>畅通 5min</span>
                  <span>中等繁忙</span>
                  <span>拥挤 30min</span>
                </div>
              </div>
            )}

            {(isZero || !hasMinutes) && queue.summary && (
              <div className="text-ts-base text-ink-2 mt-1">{queue.summary}</div>
            )}

            <div className="mt-1.5 flex items-center gap-2">
              <SourceBadge variant={queue.source_type} />
              {queue.source_url && (
                <span className="text-ts-xs italic text-ink-4">via {new URL(queue.source_url).hostname}</span>
              )}
            </div>
          </motion.div>
        )
      })}
    </div>
  )
}
