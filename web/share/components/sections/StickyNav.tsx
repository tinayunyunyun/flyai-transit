'use client'

import { useEffect, useState } from 'react'

export interface NavSection {
  id: string
  label: string
  visible?: boolean
}

interface StickyNavProps {
  sections: NavSection[]
}

/** V4 top pill-shaped nav — appears after scrolling >500px */
export default function StickyNav({ sections }: StickyNavProps) {
  const [activeSection, setActiveSection] = useState(sections[0]?.id ?? '')
  const [visible, setVisible] = useState(false)

  useEffect(() => {
    const visibleSections = sections.filter(s => s.visible !== false)
    const ids = visibleSections.map(s => s.id)

    function onScroll() {
      setVisible(window.scrollY > 500)

      const pos = window.scrollY + 200
      let active = ids[0] || ''
      for (let i = ids.length - 1; i >= 0; i--) {
        const el = document.getElementById(ids[i])
        if (el && el.offsetTop <= pos) {
          active = ids[i]
          break
        }
      }
      setActiveSection(active)
    }

    window.addEventListener('scroll', onScroll, { passive: true })
    onScroll()
    return () => window.removeEventListener('scroll', onScroll)
  }, [sections])

  function scrollTo(id: string) {
    const el = document.getElementById(id)
    if (el) window.scrollTo({ top: el.offsetTop - 100, behavior: 'smooth' })
  }

  return (
    <nav className={`sticky-nav ${visible ? 'visible' : ''}`}>
      {sections
        .filter(s => s.visible !== false)
        .map(s => (
          <button
            key={s.id}
            data-target={s.id}
            className={activeSection === s.id ? 'active' : ''}
            onClick={() => scrollTo(s.id)}
          >
            {s.label}
          </button>
        ))}
    </nav>
  )
}

/** V4 bottom mobile anchor nav — appears after hero, tracks active section via IntersectionObserver-like scroll */
export function AnchorNav({ sections }: StickyNavProps) {
  const [activeSection, setActiveSection] = useState(sections[0]?.id ?? '')
  const [visible, setVisible] = useState(false)

  useEffect(() => {
    const visibleSections = sections.filter(s => s.visible !== false)
    const ids = visibleSections.map(s => s.id)

    function onScroll() {
      const heroEl = document.getElementById('hero')
      const threshold = heroEl ? heroEl.offsetTop + heroEl.offsetHeight * 0.75 : window.innerHeight * 0.5
      setVisible(window.scrollY > threshold)

      const pos = window.scrollY + window.innerHeight * 0.4
      let active = ids[0] || ''
      for (let i = ids.length - 1; i >= 0; i--) {
        const el = document.getElementById(ids[i])
        if (el && el.offsetTop <= pos) {
          active = ids[i]
          break
        }
      }
      setActiveSection(active)
    }

    window.addEventListener('scroll', onScroll, { passive: true })
    onScroll()
    return () => window.removeEventListener('scroll', onScroll)
  }, [sections])

  function scrollTo(id: string) {
    const el = document.getElementById(id)
    if (el) window.scrollTo({ top: el.offsetTop - 60, behavior: 'smooth' })
  }

  return (
    <nav className={`anchor-nav ${visible ? 'anchor-nav--visible' : ''}`}>
      <div className="anchor-nav__track">
        {sections
          .filter(s => s.visible !== false)
          .map(s => (
            <button
              key={s.id}
              data-target={s.id}
              className={`anchor-nav__item ${activeSection === s.id ? 'anchor-nav__item--active' : ''}`}
              onClick={() => scrollTo(s.id)}
            >
              {s.label}
            </button>
          ))}
      </div>
    </nav>
  )
}
