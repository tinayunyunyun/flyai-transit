'use client'

import type { SourceBadgeVariant } from '@/types/plan'

interface SourceBadgeProps {
  variant: SourceBadgeVariant
  className?: string
}

const CONFIG: Record<SourceBadgeVariant, { label: string; cls: string }> = {
  rule: { label: '🟢 官方规则', cls: 'source-badge--rule' },
  experience: { label: '🟡 旅客经验', cls: 'source-badge--experience' },
  unknown: { label: '⚪ 待确认', cls: 'source-badge--unknown' },
}

export default function SourceBadge({ variant, className = '' }: SourceBadgeProps) {
  const cfg = CONFIG[variant] ?? CONFIG.unknown
  return (
    <span className={`source-badge ${cfg.cls} ${className}`}>
      <span className="badge-dot" />
      {cfg.label}
    </span>
  )
}
