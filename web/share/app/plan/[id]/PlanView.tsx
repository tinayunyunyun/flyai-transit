'use client'

import type { AnyPlan, TransitPlan, DelayPlan } from '@/types/plan'
import { isTransitPlan, isDelayPlan } from '@/types/plan'
import {
  mapHeroProps,
  mapStepsProps,
  mapImmigrationProps,
  mapBaggageProps,
  mapTerminalProps,
  mapBottomBarProps,
} from '@/lib/mapPlanToSections'

import StickyNav, { AnchorNav } from '@/components/sections/StickyNav'
import type { NavSection } from '@/components/sections/StickyNav'
import HeroSection from '@/components/sections/HeroSection'
import InfoStripSection, {
  buildTransitInfoCards,
  buildDelayInfoCards,
} from '@/components/sections/InfoStripSection'
import StepsSection from '@/components/sections/StepsSection'
import ImmigrationSection from '@/components/sections/ImmigrationSection'
import BaggageSection from '@/components/sections/BaggageSection'
import TerminalSection from '@/components/sections/TerminalSection'
import CommunicationSection from '@/components/sections/CommunicationSection'
import EntertainmentSection from '@/components/sections/EntertainmentSection'
import RebookingSection from '@/components/sections/RebookingSection'
import BottomBar from '@/components/sections/BottomBar'

interface PlanViewProps {
  plan: AnyPlan
  planId: string
}

export default function PlanView({ plan, planId }: PlanViewProps) {
  if (isDelayPlan(plan)) {
    return <DelayView plan={plan} planId={planId} />
  }
  if (isTransitPlan(plan)) {
    return <TransitView plan={plan} planId={planId} />
  }
  return (
    <div style={{ padding: 48, textAlign: 'center', color: 'var(--text-muted)' }}>
      无法识别的方案类型
    </div>
  )
}

/* ── Transit (normal) mode ── */
function TransitView({ plan }: { plan: TransitPlan; planId: string }) {
  const heroProps = mapHeroProps(plan)
  const stepsProps = mapStepsProps(plan)
  const immigrationProps = mapImmigrationProps(plan)
  const baggageProps = mapBaggageProps(plan)
  const terminalProps = mapTerminalProps(plan)
  const bottomBarProps = mapBottomBarProps(plan)
  const infoCards = buildTransitInfoCards(plan)

  const navSections: NavSection[] = [
    { id: 'steps', label: '转机步骤' },
    { id: 'immigration', label: '出入境规则' },
    { id: 'checkin', label: '值机托运' },
    { id: 'terminal', label: '换航站楼' },
    { id: 'phrases', label: '沟通话术' },
    { id: 'airport-ent', label: '娱乐' },
  ]

  return (
    <>
      <StickyNav sections={navSections} />
      <HeroSection hero={heroProps} plan={plan} mode="transit" />
      <InfoStripSection cards={infoCards} requestMeta={plan.request_meta ?? null} />
      <AnchorNav sections={navSections} />

      <StepsSection {...stepsProps} mode="transit" />

      {immigrationProps && (
        <ImmigrationSection
          immigration={immigrationProps}
          airportIata={plan.transit_airport.iata}
        />
      )}

      {baggageProps && <BaggageSection baggage={baggageProps} />}

      {terminalProps && (
        <TerminalSection
          terminal={terminalProps}
          airportName={plan.transit_airport.name}
          airportIata={plan.transit_airport.iata}
          concourses={plan.transit_airport.concourses}
        />
      )}

      <CommunicationSection mode="transit" />
      <EntertainmentSection />

      <div style={{ height: 80 }} />
      <BottomBar {...bottomBarProps} mode="transit" />
    </>
  )
}

/* ── Delay mode ── */
function DelayView({ plan }: { plan: DelayPlan; planId: string }) {
  const heroProps = mapHeroProps(plan)
  const stepsProps = mapStepsProps(plan)
  const bottomBarProps = mapBottomBarProps(plan)
  const verdict = plan.verdict
  const showRebooking = verdict === 'unlikely' || verdict === 'impossible' || verdict === 'cancelled'
  const infoCards = buildDelayInfoCards(plan)

  const navSections: NavSection[] = [
    { id: 'steps', label: '加急步骤' },
    { id: 'rebooking', label: '改签选择', visible: showRebooking },
    { id: 'phrases', label: '紧急话术' },
  ]

  return (
    <>
      <StickyNav sections={navSections} />
      <HeroSection hero={heroProps} plan={plan} mode="delay" delayPlan={plan} />
      <InfoStripSection cards={infoCards} />
      <AnchorNav sections={navSections} />

      <StepsSection {...stepsProps} mode="delay" />

      {showRebooking && plan.alternative_flights && plan.alternative_flights.length > 0 && (
        <RebookingSection alternativeFlights={plan.alternative_flights} />
      )}

      <CommunicationSection mode="delay" />

      <div style={{ height: 80 }} />
      <BottomBar {...bottomBarProps} mode="delay" />
    </>
  )
}
