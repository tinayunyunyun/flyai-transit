'use client'

import type { BottomBarProps } from '@/types/plan'

const PhoneIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z" />
  </svg>
)

const BookmarkIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16z" />
  </svg>
)

interface BottomBarComponentProps extends BottomBarProps {
  mode?: 'transit' | 'delay'
}

export default function BottomBar({ airlineHotline, mode = 'transit' }: BottomBarComponentProps) {
  const isDelay = mode === 'delay'
  const title = isDelay ? '紧急改签热线' : '航空公司客服热线'
  const sub = `${airlineHotline ?? '+974 4023 0000'} · 24小时`

  return (
    <div className={`bottom-bar ${isDelay ? 'bottom-bar--delay' : ''}`}>
      <div className="bottom-bar__inner">
        <div className="bottom-bar__left">
          <div className="bottom-bar__phone">
            <PhoneIcon />
          </div>
          <div>
            <div className="bottom-bar__title">{title}</div>
            <div className="bottom-bar__sub">{sub}</div>
          </div>
        </div>
        <button className="bottom-bar__cta">
          {isDelay ? (
            <>
              <PhoneIcon />
              立即致电改签
            </>
          ) : (
            <>
              <BookmarkIcon />
              离线保存全指南
            </>
          )}
        </button>
      </div>
    </div>
  )
}
