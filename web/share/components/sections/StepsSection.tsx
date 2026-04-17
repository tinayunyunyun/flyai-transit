'use client'

import { useState } from 'react'
import type { StepsProps, Step, RushStep } from '@/types/plan'
import { resolveStepImage } from '@/lib/imageResolver'
import { DELAY_SCENARIOS, SCENARIOS } from '@/components/sections/CommunicationSection'
import type { Phrase, Scenario } from '@/components/sections/CommunicationSection'
import SceneHeader from '@/components/sections/SceneHeader'

/* ── Step→Scenario mapping for delay rush mode ── */
const STEP_SCENARIO_MAP: [string, string][] = [
  ['下机', '速度下机'],
  ['安检', '快速安检'],
  ['前往', '找路/迷路'],
  ['登机', '错过登机口'],
]

function findMatchingScenario(stepTitle: string): Scenario | null {
  for (const [keyword, scenarioTitle] of STEP_SCENARIO_MAP) {
    if (stepTitle.includes(keyword)) {
      const found =
        DELAY_SCENARIOS.find(s => s.title === scenarioTitle) ??
        SCENARIOS.find(s => s.title === scenarioTitle)
      if (found) return found
    }
  }
  return null
}

function StepPhrases({ stepTitle }: { stepTitle: string }) {
  const scenario = findMatchingScenario(stepTitle)
  if (!scenario) return null

  function handleCopy(phrase: Phrase) {
    const text = `${phrase.zh}\n${phrase.en}`
    navigator.clipboard?.writeText(text)
  }

  return (
    <div className="step-phrases">
      <div className="step-phrases__head">
        {scenario.emoji} {scenario.title} · 话术
      </div>
      {scenario.phrases.slice(0, 2).map((phrase, j) => (
        <div className="step-phrases__item" key={j}>
          <div>
            <div className="step-phrases__cn">{phrase.zh}</div>
            <div className="step-phrases__en">{phrase.en}</div>
          </div>
          <button className="step-phrases__copy" onClick={() => handleCopy(phrase)}>
            复制
          </button>
        </div>
      ))}
    </div>
  )
}

interface StepsSectionProps extends StepsProps {
  mode?: 'transit' | 'delay'
}

export default function StepsSection({ steps, rushSteps, airportIata, mode = 'transit' }: StepsSectionProps) {
  const hasRush = !!rushSteps && rushSteps.length > 0
  const hasNormal = !!steps && steps.length > 0
  const isDelay = mode === 'delay'

  // Delay mode: default rush (no toggle); Transit mode: default normal, can toggle rush.
  const defaultMode: 'normal' | 'rush' = isDelay && hasRush ? 'rush' : 'normal'
  const [viewMode, setViewMode] = useState<'normal' | 'rush'>(defaultMode)

  const showRush = viewMode === 'rush' && hasRush
  const displaySteps: (Step | RushStep)[] = showRush ? rushSteps! : steps

  if (displaySteps.length === 0 && !hasRush) return null

  // Show phrase cards only in delay rush mode
  const showPhraseCards = isDelay && showRush

  const totalMinutes = displaySteps.reduce((s, st) => s + (st.estimated_minutes ?? 0), 0)

  return (
    <section className="scene" id="steps">
      <div className="scene__inner">
        <SceneHeader
          sceneNumber="SCENE 01"
          title={isDelay ? '加急转机步骤' : '转机步骤'}
          subtitle={isDelay ? '时间紧迫，请按加急流程执行' : '跟着指示牌走，轻松完成中转'}
        />

        {/* Toggle (transit only, when both sets are available) */}
        {!isDelay && hasNormal && hasRush && (
          <div className="steps__toggle">
            <button
              className={`steps__toggle-btn ${viewMode === 'normal' ? 'active' : ''}`}
              onClick={() => setViewMode('normal')}
            >
              常规版 (建议)
            </button>
            <button
              className={`steps__toggle-btn ${viewMode === 'rush' ? 'active' : ''}`}
              onClick={() => setViewMode('rush')}
            >
              加急版 (&lt; 1h)
            </button>
          </div>
        )}

        {/* Top progress bar */}
        {totalMinutes > 0 && (
          <div className="steps__bar">
            <span className="steps__bar-label">约 {totalMinutes} 分钟</span>
            <div className="steps__bar-track">
              <div className="steps__bar-fill" />
            </div>
          </div>
        )}

        {/* Step list */}
        <div className="steps__list">
          {displaySteps.map((step) => {
            const bg = step.image_key ? resolveStepImage(airportIata, step.image_key) : null
            return (
              <div className="step cin-reveal cin-reveal--in" key={step.step_number}>
                <div
                  className="step__img"
                  style={bg ? { backgroundImage: `url('${bg}')` } : undefined}
                >
                  {step.estimated_minutes != null && (
                    <span className="step__time">~{step.estimated_minutes} MIN</span>
                  )}
                </div>
                <div className="step__body">
                  <div className="step__idx">{String(step.step_number).padStart(2, '0')}</div>
                  <h3 className="step__title">{step.title}</h3>
                  <p className="step__desc">{step.description}</p>
                  {'common_mistake' in step && step.common_mistake && (
                    <p className="step__warn">⚠ {step.common_mistake}</p>
                  )}
                  {showPhraseCards && <StepPhrases stepTitle={step.title} />}
                </div>
              </div>
            )
          })}
        </div>
      </div>
    </section>
  )
}
