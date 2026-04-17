'use client'

const FloppyIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/>
    <polyline points="17 21 17 13 7 13 7 21"/>
    <polyline points="7 3 7 8 15 8"/>
  </svg>
)

interface SceneHeaderProps {
  sceneNumber: string
  title: string
  subtitle?: string
  showSave?: boolean
  onSave?: () => void
}

/** V4 .scene__header — SCENE label on top, title + subtitle, save button absolute top-right */
export default function SceneHeader({ sceneNumber, title, subtitle, showSave = true, onSave }: SceneHeaderProps) {
  return (
    <div className="scene__header">
      <div className="scene__label">{sceneNumber}</div>
      <h2 className="scene__title">{title}</h2>
      {subtitle && <p className="scene__subtitle">{subtitle}</p>}
      {showSave && (
        <button
          className="scene__save"
          onClick={onSave ?? (() => alert('已保存到相册'))}
        >
          <FloppyIcon />
          一键保存
        </button>
      )}
    </div>
  )
}
