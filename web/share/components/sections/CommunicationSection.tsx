'use client'

import SceneHeader from '@/components/sections/SceneHeader'

export interface Phrase {
  zh: string
  en: string
}

export interface Scenario {
  emoji: string
  title: string
  pain: string
  phrases: Phrase[]
}

export const SCENARIOS: Scenario[] = [
  {
    emoji: '🧳',
    title: '行李确认',
    pain: '不确定行李是否直达',
    phrases: [
      { zh: '① 请帮我看一下行李小票，最终目的地是不是 LHR？', en: 'Could you check my baggage tag — is the final destination LHR?' },
      { zh: '② 如果行李不是直达的，我在哪里取行李重新托运？', en: "If it's not tagged through, where do I collect and re-check?" },
      { zh: '③ 行李小票上写的最后一个代码是什么意思？', en: 'What does the last code on my baggage tag mean?' },
    ],
  },
  {
    emoji: '🔍',
    title: '找路/迷路',
    pain: '免税区太大走岔了',
    phrases: [
      { zh: '① 我要去 B12 登机口，怎么走最快？大概多久？', en: 'How do I get to Gate B12 fastest? How long?' },
      { zh: '② 转机安检通道在哪？我跟着指示牌走到了入境通道。', en: 'Where is the transfer security? I accidentally followed the arrivals signs.' },
      { zh: '③ 这里有没有机场内部交通可以到 B 区？', en: 'Is there a shuttle or train to Concourse B?' },
    ],
  },
  {
    emoji: '🛂',
    title: '安检沟通',
    pain: '听不懂安检员指令',
    phrases: [
      { zh: '① 我听不懂英语，请指给我看需要怎么做（出示此句）', en: "I don't understand English. Please show me what to do." },
      { zh: '② 这个充电宝可以带上飞机吗？多大容量的不行？', en: "Can I bring this power bank on board? What's the limit?" },
      { zh: '③ 液体超了，可以倒掉一些吗？还是必须全部扔掉？', en: 'Can I pour some out, or must I discard it all?' },
    ],
  },
  {
    emoji: '☎',
    title: '登机口变更',
    pain: '广播听不懂、登机口换了',
    phrases: [
      { zh: '① 航班 QR456 登机口换了吗？新的在哪里？', en: 'Has the gate for flight QR456 changed? Where is the new gate?' },
      { zh: '② 我在原来的登机口等了很久没人，是不是已经换地方了？', en: "I've been waiting at the old gate with no one around. Has it moved?" },
      { zh: '③ 这个航班是不是延误了？预计什么时候登机？', en: 'Is this flight delayed? When will boarding start?' },
    ],
  },
]

export const DELAY_SCENARIOS: Scenario[] = [
  {
    emoji: '⚡',
    title: '速度下机',
    pain: '请求优先下机 / 机组广播协助',
    phrases: [
      { zh: '① 我有紧张的转机，能不能请前排旅客先让我过去？', en: 'I have a tight connection. Could you let me pass through, please?' },
      { zh: '② 请机组广播一下，我的转机航班快关门了。', en: 'Could the crew announce that I have a tight connection? My next flight is about to close.' },
      { zh: '③ 我需要最快速度下机，请问从哪个出口最近？', en: 'I need to deplane as fast as possible. Which exit is closest?' },
    ],
  },
  {
    emoji: '🏃',
    title: '快速安检',
    pain: '紧急通道 / 插队请求',
    phrases: [
      { zh: '① 我转机时间很紧，请问有没有快速通道？', en: 'My connection is very tight. Is there an express security lane?' },
      { zh: '② 我的航班马上关门了，可以让我插个队吗？非常感谢！', en: 'My flight is about to close. May I go ahead? Thank you so much!' },
      { zh: '③ 请问优先通道在哪里？我有紧急转机。', en: 'Where is the priority lane? I have an urgent connection.' },
    ],
  },
  {
    emoji: '📢',
    title: '错过登机口',
    pain: '联系机组 / 替代登机',
    phrases: [
      { zh: '① 我的航班 QR456 是不是已经关门了？还有机会登机吗？', en: 'Has flight QR456 closed boarding? Is there still a chance to board?' },
      { zh: '② 请帮我联系登机口，告诉他们我正在赶过来。', en: 'Please contact the gate and tell them I am on my way.' },
      { zh: '③ 如果错过了，最近的改签柜台在哪里？', en: "If I've missed it, where is the nearest rebooking counter?" },
    ],
  },
  {
    emoji: '✈',
    title: '改签柜台',
    pain: '说明转机情况 / 申请改签',
    phrases: [
      { zh: '① 我因为航班延误错过了转机，请帮我改签最近的一班。', en: 'I missed my connection due to a delay. Please rebook me on the next available flight.' },
      { zh: '② 我是联程票，因为你们的航班延误了。这个应该免费改签吧？', en: 'I have a through ticket. Your flight was delayed. This should be a free rebooking, right?' },
      { zh: '③ 最近一班去伦敦的航班是几点？还有没有同航司的？', en: 'When is the next flight to London? Are there any on the same airline?' },
    ],
  },
]

function handleCopy(phrase: Phrase) {
  const text = `${phrase.zh}\n${phrase.en}`
  navigator.clipboard?.writeText(text)
}

interface CommunicationSectionProps {
  mode?: 'transit' | 'delay'
}

/** V4 communication — .phr-card stack with head + phr-item rows */
export default function CommunicationSection({ mode = 'transit' }: CommunicationSectionProps) {
  const scenarios = mode === 'delay' ? DELAY_SCENARIOS : SCENARIOS
  const isDelay = mode === 'delay'

  return (
    <section className="scene" id="phrases">
      <div className="scene__inner">
        <SceneHeader
          sceneNumber={isDelay ? 'SCENE 03' : 'SCENE 05'}
          title={isDelay ? '紧急沟通话术' : '沟通话术'}
          subtitle={isDelay ? '紧急情况下出示给工作人员' : '中英对照，出示给对方看即可'}
        />

        <div className="phrases-stack">
          {scenarios.map((scenario, i) => (
            <div className="phr-card cin-reveal cin-reveal--in" key={i}>
              <div className="phr-card__head">
                <span className="phr-card__icon">{scenario.emoji}</span>
                <span className="phr-card__title">{scenario.title}</span>
                <span className="phr-card__hint">{scenario.pain}</span>
              </div>
              <div>
                {scenario.phrases.map((phrase, j) => (
                  <div className="phr-item" key={j}>
                    <div>
                      <div className="phr-cn">{phrase.zh}</div>
                      <div className="phr-en">{phrase.en}</div>
                    </div>
                    <button className="phr-copy" onClick={() => handleCopy(phrase)}>
                      复制
                    </button>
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
