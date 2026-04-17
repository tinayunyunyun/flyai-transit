'use client'

import type { AlternativeFlight } from '@/types/plan'
import SceneHeader from '@/components/sections/SceneHeader'

const PhoneIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z" />
  </svg>
)

const IATA_CITY_ZH: Record<string, string> = {
  LHR: '伦敦', PEK: '北京', PVG: '上海', CAN: '广州', HKG: '香港',
  NRT: '东京', ICN: '首尔', SIN: '新加坡', DOH: '多哈', DXB: '迪拜',
  CDG: '巴黎', FRA: '法兰克福', AMS: '阿姆斯特丹', IST: '伊斯坦布尔',
  BKK: '曼谷', KUL: '吉隆坡', SYD: '悉尼', LAX: '洛杉矶', JFK: '纽约',
}

function formatDestination(iata: string | null | undefined): string {
  if (!iata) return '--'
  const zh = IATA_CITY_ZH[iata.toUpperCase()]
  return zh ? `${zh} ${iata}` : iata
}

function formatDateTime(isoStr: string | null | undefined): string {
  if (!isoStr) return '--'
  try {
    const d = new Date(isoStr)
    const month = String(d.getMonth() + 1).padStart(2, '0')
    const day = String(d.getDate()).padStart(2, '0')
    const hour = String(d.getHours()).padStart(2, '0')
    const min = String(d.getMinutes()).padStart(2, '0')
    return `${month}/${day} ${hour}:${min}`
  } catch {
    return '--'
  }
}

interface RebookingSectionProps {
  alternativeFlights: AlternativeFlight[]
  rebookingAdvice?: string
}

export default function RebookingSection({ alternativeFlights, rebookingAdvice }: RebookingSectionProps) {
  if (!alternativeFlights || alternativeFlights.length === 0) return null

  return (
    <section className="scene scene--alt" id="rebooking">
      <div className="scene__inner">
        <SceneHeader
          sceneNumber="SCENE 02"
          title="改签选择"
          subtitle="备选航班与改签建议"
          showSave={false}
        />

        <div className="rebook-card cin-reveal cin-reveal--in">
          <div className="rebook-header">
            <h3>✈️ 备选航班</h3>
            <p>以下航班可作为改签选择，同航司优先</p>
          </div>

          <div className="rebook-table-wrap">
            <table className="rebook-table">
              <thead>
                <tr>
                  <th>航班号</th>
                  <th>出发</th>
                  <th>目的地</th>
                  <th>航司</th>
                  <th>登机口</th>
                  <th>优先级</th>
                  <th>备注</th>
                </tr>
              </thead>
              <tbody>
                {alternativeFlights.map((flight, i) => (
                  <tr key={i}>
                    <td className="rebook-flight">{flight.flight_iata}</td>
                    <td>{formatDateTime(flight.scheduled_departure)}</td>
                    <td className="rebook-dest">{formatDestination(flight.arrival_iata)}</td>
                    <td>{flight.airline_name ?? '--'}</td>
                    <td>{flight.gate ?? '--'}</td>
                    <td>
                      <span
                        className={`rebook-priority ${
                          flight.same_airline ? 'rebook-priority--l1' : 'rebook-priority--l2'
                        }`}
                      >
                        {flight.same_airline ? '同航司优先' : '其他航司'}
                      </span>
                    </td>
                    <td className="rebook-note-text">{flight.rebooking_note}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="rebook-footer">
            <p className="rebook-note-text">
              {rebookingAdvice ?? '建议尽快联系航空公司客服或前往服务柜台办理改签'}
            </p>
            <button className="rebook-cta">
              <PhoneIcon />
              立即致电改签
            </button>
          </div>
        </div>
      </div>
    </section>
  )
}
