'use client'

import { motion } from 'framer-motion'
import type { AlternativeFlight } from '@/types/plan'
import SourceBadge from './SourceBadge'

interface AlternativeFlightListProps {
  flights: AlternativeFlight[]
  targetIata: string
}

function formatTime(iso: string | null | undefined): string {
  if (!iso) return '待确认'
  const d = new Date(iso)
  if (isNaN(d.getTime())) return '待确认'
  return d.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit', hour12: false, timeZone: 'Asia/Qatar' })
}

function formatDate(iso: string | null | undefined): string {
  if (!iso) return ''
  const d = new Date(iso)
  if (isNaN(d.getTime())) return ''
  return d.toLocaleDateString('zh-CN', { month: 'numeric', day: 'numeric', timeZone: 'Asia/Qatar' })
}

export default function AlternativeFlightList({ flights, targetIata }: AlternativeFlightListProps) {
  if (!flights || flights.length === 0) return null

  return (
    <div className="space-y-2">
      {flights.map((flight, i) => (
        <motion.div
          key={flight.flight_iata}
          initial={{ opacity: 0, x: -12 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: i * 0.08, duration: 0.3 }}
          className={`relative flex items-start gap-3 p-3 rounded-xl border transition-colors ${
            flight.same_airline
              ? 'border-blue-200 bg-blue-50'
              : 'border-gray-100 bg-gray-50'
          }`}
        >
          {flight.same_airline && (
            <span className="absolute top-2 right-2 text-xs font-medium text-blue-600 bg-blue-100 px-2 py-0.5 rounded-full">
              同航司
            </span>
          )}

          {/* Flight identifier */}
          <div className="flex-shrink-0 w-16">
            <div className={`text-sm font-bold ${flight.same_airline ? 'text-blue-700' : 'text-gray-700'}`}>
              {flight.flight_iata}
            </div>
            <div className="text-xs text-gray-400 mt-0.5 truncate">{flight.airline_name ?? flight.flight_iata}</div>
          </div>

          {/* Times */}
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 text-sm">
              <span className="font-semibold text-gray-800">{formatTime(flight.scheduled_departure)}</span>
              <svg className="w-3 h-3 text-gray-300 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14 5l7 7m0 0l-7 7m7-7H3" />
              </svg>
              <span className="font-semibold text-gray-800">{formatTime(flight.scheduled_arrival)}</span>
              <span className="text-xs text-gray-400 ml-1">→ {targetIata}</span>
            </div>
            <div className="text-xs text-gray-400 mt-0.5">{formatDate(flight.scheduled_departure)}</div>

            {flight.gate && (
              <div className="mt-1 text-xs text-gray-500">
                登机口 <span className="font-medium text-gray-700">{flight.gate}</span>
              </div>
            )}

            <div className="mt-1.5 text-xs text-gray-500 leading-relaxed">
              {flight.rebooking_note}
            </div>
          </div>

          {/* Source */}
          <div className="flex-shrink-0 self-start mt-0.5">
            <SourceBadge variant={flight.source_type} />
          </div>
        </motion.div>
      ))}
    </div>
  )
}
