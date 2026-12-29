import { useState } from 'react'
import { Moon, Plus, Sun } from 'lucide-react'
import type { HealthResponse } from '../types'
import { chooseTheme, storedTheme } from './theme'
import { useMediaQuery } from './useMediaQuery'

function BrandMark() {
  return (
    <svg width="38" height="20" viewBox="0 0 38 20" aria-hidden>
      <path d="M0 10h38" stroke="var(--ink)" strokeWidth="4" />
      <circle cx="19" cy="10" r="7.5" fill="var(--go-lamp)" stroke="var(--ink)" strokeWidth="4" />
    </svg>
  )
}

const SERVICE_NAMES: Record<string, string> = {
  database: 'Database',
  chroma: 'Chroma',
  ollama: 'Ollama',
  fallback_model: 'Fallback model',
  git: 'Git',
  github: 'GitHub',
}

/** Names the service that is down, because "degraded" does not tell anyone what to fix. */
function healthSummary(health: HealthResponse | null): string {
  if (!health) return 'API not reachable'
  const down = Object.entries(health.components).filter(([, component]) => !component.ok)
  if (down.length === 0) return 'All services ready'
  if (down.length === 1) return `${SERVICE_NAMES[down[0][0]] ?? down[0][0]} not available`
  return `${down.length} services not available`
}

function Health({ health }: { health: HealthResponse | null }) {
  const summary = healthSummary(health)
  const lamp = !health ? 'stop' : health.status === 'ok' ? 'go' : 'hold'
  return (
    <>
      <button
        type="button"
        className="inline-flex min-h-10 items-center gap-2.5 rounded px-2 text-[15px]"
        popoverTarget="services"
        aria-label={`Services: ${summary}`}
      >
        <span className={`lamp lamp-${lamp}`} />
        <span className="health-text">{summary}</span>
      </button>
      <div id="services" popover="auto" className="services">
        {health ? (
          <ul>
            {Object.entries(health.components).map(([name, component]) => (
              <li key={name}>
                <span className={`lamp ${component.ok ? 'lamp-go' : 'lamp-stop'}`} />
                <b className="font-semibold">{SERVICE_NAMES[name] ?? name}</b>
                <span className="quiet">{component.detail}</span>
              </li>
            ))}
          </ul>
        ) : (
          <p className="py-2 text-[15px]">
            The API did not answer. Start it with <span className="code">make backend</span>, then
            reload this page.
          </p>
        )}
      </div>
    </>
  )
}

function ThemeButton() {
  const [chosen, setChosen] = useState(storedTheme)
  const systemDark = useMediaQuery('(prefers-color-scheme: dark)')
  const theme = chosen ?? (systemDark ? 'dark' : 'light')
  const next = theme === 'dark' ? 'light' : 'dark'
  return (
    <button
      type="button"
      className="icon-button"
      aria-label={`Switch to ${next} theme`}
      onClick={() => {
        chooseTheme(next)
        setChosen(next)
      }}
    >
      {theme === 'dark' ? <Sun size={19} /> : <Moon size={19} />}
    </button>
  )
}

export function Masthead({
  health,
  onHome,
  onNewScan,
}: {
  health: HealthResponse | null
  onHome: () => void
  /** Absent on the home page, which already shows the scan form. */
  onNewScan: (() => void) | null
}) {
  return (
    <header className="masthead">
      <button type="button" className="brand sign" onClick={onHome} aria-label="OROD home">
        <BrandMark /> OROD
      </button>
      <div className="flex items-center gap-2">
        <Health health={health} />
        <ThemeButton />
        {onNewScan && (
          <button type="button" className="button button-solid ml-1" onClick={onNewScan}>
            <Plus size={17} strokeWidth={2.4} /> New scan
          </button>
        )}
      </div>
    </header>
  )
}
