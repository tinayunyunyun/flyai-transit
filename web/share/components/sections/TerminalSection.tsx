'use client'

import type { TerminalProps } from '@/types/plan'
import SceneHeader from '@/components/sections/SceneHeader'

interface TerminalSectionProps {
  terminal: TerminalProps
  airportName: string
  airportIata: string
  concourses: string[] | null
}

/** V4 terminal section — intro paragraph + transport grid (bus/metro/taxi/uber) */
export default function TerminalSection({
  terminal,
  airportName,
  airportIata,
}: TerminalSectionProps) {
  const iata = airportIata?.toUpperCase() ?? ''
  const isDOH = iata === 'DOH'
  const needsChange = terminal.needsChange

  // Transport data — Phase 1 DOH specific, others generic fallback
  const transports = isDOH
    ? [
        { icon: '🚇', name: '多哈地铁红线', desc: '直达 T1，票价 2 里亚尔（约 4 元），30-40 分钟到市区' },
        { icon: '🚌', name: '公交线路', desc: '747 / 777 / 109 路到市中心' },
        { icon: '🚕', name: '出租车', desc: '航站楼外排队，24 小时运营' },
        { icon: '📱', name: 'Uber / Careem', desc: 'DOH 可用，APP 叫车方便' },
      ]
    : [
        { icon: '🚌', name: '机场摆渡', desc: '官方摆渡巴士，免费连接航站楼' },
        { icon: '🚕', name: '出租车', desc: '航站楼外排队' },
        { icon: '📱', name: '网约车', desc: 'Uber / 当地 APP' },
      ]

  const subtitle = needsChange
    ? `本次转机需要换航站楼：${terminal.fromConcourse ?? '?'} → ${terminal.toConcourse ?? '?'}`
    : '本次转机无需换航站楼'

  const introText = needsChange
    ? `您需要从 ${terminal.fromConcourse ?? '?'} 区前往 ${terminal.toConcourse ?? '?'} 区，建议留出充足步行或接驳时间。`
    : isDOH
      ? '哈马德国际机场为单航站楼设计，本次转机无需换航站楼。5 个 Concourse（A-E）之间步行或乘接驳车可达。'
      : `${airportName}（${airportIata}）为单体航站楼，本次转机无需换航站楼。`

  return (
    <section className="scene scene--alt" id="terminal">
      <div className="scene__inner">
        <SceneHeader
          sceneNumber="SCENE 04"
          title="换航站楼 / 换机场指引"
          subtitle={subtitle}
        />

        <div className="terminal__intro cin-reveal cin-reveal--in">
          <p>
            {introText}
            <br />
            <br />
            如需出境游览多哈，以下交通方式可供参考：
          </p>
        </div>

        <div className="transport-grid">
          {transports.map((t, i) => (
            <div className="transport-card cin-reveal cin-reveal--in" key={i}>
              <div className="transport-card__icon">{t.icon}</div>
              <div>
                <div className="transport-card__name">{t.name}</div>
                <div className="transport-card__desc">{t.desc}</div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
