'use client'

import { useState } from 'react'
import type { BaggageProps } from '@/types/plan'
import SceneHeader from '@/components/sections/SceneHeader'

const CheckIcon = () => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
    <polyline points="20 6 9 17 4 12" />
  </svg>
)

function verdictDisplay(baggage: BaggageProps) {
  if (baggage.verdict === 'likely_through') {
    return {
      cls: '',
      icon: <CheckIcon />,
      text: '当前为联程航班，大概率无需行李托运。建议再次咨询柜台确认，同时可查看行李小票作为依据。',
    }
  }
  if (baggage.verdict === 'recheck_required') {
    return {
      cls: 'baggage-status--orange',
      icon: null,
      text: '当前为非联程航班，大概率需重新值机并办理行李托运。建议咨询柜台确认，同时可查看行李小票作为依据。',
    }
  }
  return {
    cls: 'baggage-status--gray',
    icon: null,
    text: '请向值机柜台确认行李是否需要重新托运',
  }
}

const TAB_DATA = [
  {
    label: '无需值机 & 行李直达',
    steps: [['1', '下机直走', '转机通道'], ['2', '过安检'], ['3', '到登机口', '等候']],
  },
  {
    label: '需要重新值机',
    steps: [
      ['1', '下机找转机', '值机柜台'],
      ['2', '办理后段', '登机牌'],
      ['3', '过安检'],
      ['4', '到登机口', '等候'],
    ],
  },
  {
    label: '需要值机 & 托运',
    steps: [
      ['1', '走入境通道', '取行李'],
      ['2', '找值机柜台', '重新托运'],
      ['3', '过安检出发'],
      ['4', '到登机口', '等候'],
    ],
  },
]

interface BaggageSectionProps {
  baggage: BaggageProps
}

export default function BaggageSection({ baggage }: BaggageSectionProps) {
  const display = verdictDisplay(baggage)
  const destination = baggage.tagDestination ?? 'LHR'
  const transitHint = 'DOH' // shown as the transit-code fallback

  // Default tab follows verdict
  const defaultTab =
    baggage.verdict === 'recheck_required' ? 2 : 0
  const [activeTab, setActiveTab] = useState(defaultTab)

  return (
    <section className="scene" id="checkin">
      <div className="scene__inner">
        <SceneHeader
          sceneNumber="SCENE 03"
          title="值机托运"
          subtitle="确认行李是否直挂"
        />

        {/* Sub A + B: verdict card + teaching */}
        <div className="baggage-card cin-reveal cin-reveal--in">
          <div className="baggage-top">
            <div>
              <h3>本次行程是否需要重新托运？</h3>
              <div className={`baggage-status ${display.cls}`}>
                {display.icon}
                {display.text}
              </div>
            </div>
          </div>
          <div className="baggage-body">
            <div>
              <h4>行李小票怎么看</h4>
              <div className="judge-list">
                <div className="judge-item">
                  <div className="judge-num">1</div>
                  <span>翻到登机牌背面或找到单独的行李贴纸</span>
                </div>
                <div className="judge-item">
                  <div className="judge-num">2</div>
                  <span>
                    看最后一个三字码，如果是 <strong style={{ color: 'var(--text-bright)' }}>{destination}</strong>，说明行李直达
                  </span>
                </div>
                <div className="judge-item">
                  <div className="judge-num">3</div>
                  <span>
                    若为 <strong style={{ color: 'var(--text-bright)' }}>{transitHint}</strong>，则需在转机行李转盘取出再托运
                  </span>
                </div>
                <div className="judge-item">
                  <div className="judge-num">4</div>
                  <span>如不确定，在出发值机柜台或中转服务台询问工作人员</span>
                </div>
              </div>
            </div>
            <div className="ticket-mock">
              <div className="ticket">
                <div className="barcode">|||||||||||</div>
                <div className="dest-label">Destination</div>
                <div className="dest-code">{destination}</div>
                <div className="divider" />
                <div className="tag-label">行李标签</div>
              </div>
              <p className="ticket-caption">认准最终目的地代码 {destination}</p>
            </div>
          </div>
        </div>

        {/* Sub C: Tabs always visible, verdict anchors default */}
        <div className="baggage-tabs-card cin-reveal cin-reveal--in">
          <div className="baggage-tabs-header">
            <h3>操作步骤</h3>
          </div>
          <div className="baggage-tabs">
            {TAB_DATA.map((tab, i) => (
              <button
                key={i}
                className={`baggage-tab ${activeTab === i ? 'active' : ''}`}
                onClick={() => setActiveTab(i)}
              >
                {tab.label}
              </button>
            ))}
          </div>
          {TAB_DATA.map((tab, i) => (
            <div key={i} className={`tab-content ${activeTab === i ? 'active' : ''}`}>
              <div className="tab-step-list">
                {tab.steps.map((stepParts, j) => (
                  <div className="tab-step-h" key={j}>
                    <div className="tab-step-num">{stepParts[0]}</div>
                    <span>
                      {stepParts.slice(1).map((line, k) => (
                        <span key={k}>
                          {line}
                          {k < stepParts.slice(1).length - 1 && <br />}
                        </span>
                      ))}
                    </span>
                    {j < tab.steps.length - 1 && <span className="arrow">→</span>}
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
