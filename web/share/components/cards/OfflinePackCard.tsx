'use client'

import { useState } from 'react'

interface OfflinePackCardProps {
  airlineHotline: string
  airportInfoDesk: string
  freeWifi: string
  airlineName?: string
  shareUrl?: string
}

function CopyButton({ text }: { text: string }) {
  const [copied, setCopied] = useState(false)

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(text)
    } catch {
      const el = document.createElement('textarea')
      el.value = text
      document.body.appendChild(el)
      el.select()
      document.execCommand('copy')
      document.body.removeChild(el)
    }
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <button
      onClick={handleCopy}
      className={`flex-shrink-0 px-3.5 py-2 min-h-[36px] border font-body text-ts-xs font-semibold cursor-pointer transition-all duration-150 ${
        copied
          ? 'bg-sage-bg border-sage text-sage'
          : 'bg-bg-card border-div text-ink-3 hover:border-gold hover:text-gold'
      }`}
    >
      {copied ? '已复制' : '复制'}
    </button>
  )
}

export default function OfflinePackCard({
  airlineHotline,
  airportInfoDesk,
  freeWifi,
  airlineName,
  shareUrl,
}: OfflinePackCardProps) {
  const [allCopied, setAllCopied] = useState(false)

  const handleCopyAll = async () => {
    const all = [
      '=== FlyAI Transit 离线信息 ===\n',
      `${airlineName ?? '航空公司'} 客服: ${airlineHotline}`,
      `机场问讯台: ${airportInfoDesk}`,
      `WiFi: ${freeWifi}`,
      shareUrl ? `\nPlan: ${shareUrl}` : '',
    ].join('\n')

    try {
      await navigator.clipboard.writeText(all)
    } catch {
      const el = document.createElement('textarea')
      el.value = all
      document.body.appendChild(el)
      el.select()
      document.execCommand('copy')
      document.body.removeChild(el)
    }
    setAllCopied(true)
    setTimeout(() => setAllCopied(false), 2500)
  }

  const rows = [
    { icon: '📞', label: `${airlineName ?? '航空公司'} 客服热线`, value: airlineHotline },
    { icon: '🛎️', label: '机场问讯台', value: airportInfoDesk },
    { icon: '📶', label: '免费 Wi-Fi', value: freeWifi },
  ]

  return (
    <div>
      {rows.map((row) => (
        <div
          key={row.label}
          className="flex items-center gap-3 p-3 px-3.5 bg-bg border border-div-soft mb-2 last:mb-0 transition-all duration-150 hover:border-gold hover:bg-gold-pale"
        >
          <div className="text-[16px] flex-shrink-0 w-7 text-center">{row.icon}</div>
          <div className="flex-1 min-w-0">
            <div className="text-ts-xs text-ink-4 font-medium">{row.label}</div>
            <div className="text-ts-base font-semibold text-ink mt-0.5">{row.value}</div>
          </div>
          <CopyButton text={row.value} />
        </div>
      ))}

      {/* Copy all button */}
      <button
        onClick={handleCopyAll}
        className={`flex items-center justify-center gap-1.5 w-full p-2.5 mt-3 border rounded-sm font-body text-[13px] font-semibold cursor-pointer transition-all duration-150 ${
          allCopied
            ? 'bg-sage-bg border-sage text-sage'
            : 'bg-gold-dim border-gold text-gold hover:bg-gold-pale hover:border-gold-bright'
        }`}
      >
        {allCopied ? '✅ 已复制全部信息' : '📋 一键复制全部离线信息'}
      </button>

      <div className="text-center mt-3.5 pt-2.5 border-t border-dashed border-div-soft text-[11px] text-ink-4">
        ☁️ 建议截图保存 · 离线可用
      </div>
    </div>
  )
}
