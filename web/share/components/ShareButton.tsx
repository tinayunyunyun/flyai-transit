'use client'

import { useState } from 'react'

interface ShareButtonProps {
  shareUrl: string
  planId: string
  targetId?: string
}

export default function ShareButton({ shareUrl, targetId = 'plan-content' }: ShareButtonProps) {
  const [copying, setCopying] = useState(false)
  const [screenshotting, setScreenshotting] = useState(false)

  const handleCopyLink = async () => {
    try {
      await navigator.clipboard.writeText(shareUrl)
    } catch {
      const el = document.createElement('textarea')
      el.value = shareUrl
      document.body.appendChild(el)
      el.select()
      document.execCommand('copy')
      document.body.removeChild(el)
    }
    setCopying(true)
    setTimeout(() => setCopying(false), 2000)
  }

  const handleScreenshot = async () => {
    setScreenshotting(true)
    try {
      const html2canvas = (await import('html2canvas')).default
      const el = document.getElementById(targetId)
      if (!el) return

      const canvas = await html2canvas(el, {
        backgroundColor: '#0c0b15',
        scale: 2,
        useCORS: true,
        scrollY: -window.scrollY,
        windowWidth: document.documentElement.scrollWidth,
        windowHeight: document.documentElement.scrollHeight,
      })

      const link = document.createElement('a')
      link.download = `flyai-transit-plan.png`
      link.href = canvas.toDataURL('image/png')
      link.click()
    } catch (err) {
      console.error('Screenshot failed', err)
    } finally {
      setScreenshotting(false)
    }
  }

  return (
    <div className="flex items-center gap-2">
      <button
        onClick={handleCopyLink}
        className="inline-flex items-center gap-[5px] px-4 py-2 rounded-sm font-body text-ts-sm font-semibold tracking-wide min-h-[36px] cursor-pointer border border-div bg-bg-card text-ink-3 transition-all duration-150 hover:border-gold hover:text-gold"
      >
        {copying ? '已复制' : '复制链接'}
      </button>

      <button
        onClick={handleScreenshot}
        disabled={screenshotting}
        className="inline-flex items-center gap-[5px] px-4 py-2 rounded-sm font-body text-ts-sm font-semibold tracking-wide min-h-[36px] cursor-pointer border-none bg-gold text-bg-dark shadow-[0_4px_12px_rgba(212,160,32,0.25)] transition-all duration-150 hover:-translate-y-px hover:bg-gold-bright disabled:opacity-60"
      >
        {screenshotting ? '截图中…' : '截图分享'}
      </button>
    </div>
  )
}
