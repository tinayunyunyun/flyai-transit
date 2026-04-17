'use client'

import type { ImmigrationProps } from '@/types/plan'
import SceneHeader from '@/components/sections/SceneHeader'

interface ImmigrationSectionProps {
  immigration: ImmigrationProps
  airportIata: string
}

/** V4 immigration — two columns (official left, experience right) */
export default function ImmigrationSection({ immigration, airportIata }: ImmigrationSectionProps) {
  const { required, reason, visa } = immigration

  // Left column: combine immigration reason + visa conditions
  const officialItems: string[] = []
  if (reason) officialItems.push(reason)
  if (visa?.summary) officialItems.push(visa.summary)
  if (visa?.conditions) officialItems.push(...visa.conditions)
  if (officialItems.length === 0) {
    officialItems.push(
      required === false
        ? '转机无需入境'
        : required === true
          ? '需通过入境检查'
          : '建议向工作人员确认',
    )
  }

  const consulateText = visa?.disclaimer || '请以航司柜台 / 机场官方 / 出入境管理部门为准'

  // Right column: experience tips (Phase 1 hard-coded for DOH)
  const tips = airportIata?.toUpperCase() === 'DOH'
    ? [
        '转机通道标识清晰，跟着 Transfer 走即可',
        '无需填写入境卡',
        '冷气较足，建议带薄外套',
      ]
    : [
        '留意头顶指示牌 Transfer / Connections',
        '转机无需填写入境卡',
        '冷气较足，建议携带薄外套',
      ]

  const immBg = `/images/${airportIata.toLowerCase()}/discover.jpg`

  return (
    <section
      className="scene scene--alt"
      id="immigration"
      style={{ position: 'relative', overflow: 'hidden' }}
    >
      <div
        className="imm__bg"
        style={{ backgroundImage: `url('${immBg}')` }}
      />
      <div className="scene__inner">
        <SceneHeader
          sceneNumber="SCENE 02"
          title="出入境规则"
          subtitle="转机通道直通，一般无需入境"
        />

        <div className="imm__grid">
          {/* Left column: official requirements */}
          <div className="imm__col cin-reveal cin-reveal--in">
            <div className="imm__col-head">
              当地入境 / 过境要求
              <span className="imm__badge imm__badge--official">官方来源</span>
            </div>
            <ul className="imm__items">
              {officialItems.slice(0, 5).map((item, i) => (
                <li className="imm__item" key={i}>{item}</li>
              ))}
            </ul>
            <div className="imm__col-head" style={{ marginTop: 24 }}>
              中国领事馆相关要求
              <span className="imm__badge imm__badge--official">官方来源</span>
            </div>
            <ul className="imm__items">
              <li className="imm__item">{consulateText}</li>
            </ul>
          </div>

          {/* Right column: traveller experience */}
          <div className="imm__col cin-reveal cin-reveal--in">
            <div className="imm__col-head">
              旅客经验提醒
              <span className="imm__badge imm__badge--exp">实际经验</span>
            </div>
            <ul className="imm__items">
              {tips.map((tip, i) => (
                <li className="imm__item" key={i}>{tip}</li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </section>
  )
}
