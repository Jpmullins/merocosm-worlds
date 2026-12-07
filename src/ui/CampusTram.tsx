import { useMemo, useReducer, useRef, useState } from 'react'
import type { SocietyNode } from '../shared/society.js'
import { createCampusTram } from './luma-tram-route.js'
import type { TramStatus } from './luma-tram-route.js'
import { campusLayout } from './organization-landscape.js'
import type { Landscape } from './organization-landscape.js'
import type { GroundRect } from './luma-grounds.js'

export type CampusTramController = { services: readonly ReturnType<typeof createCampusTram>[]; report(): void }

export function useCampusTram(nodes: SocietyNode[], landscape: Landscape, scope: string, outdoor: boolean,
  existing: ReturnType<typeof campusLayout> = undefined, water: readonly GroundRect[] = []) {
  const [chosen, setChosen] = useState<string>()
  const [, refresh] = useReducer(version => version + 1, 0)
  const hasStops = outdoor && landscape !== 'bare' && nodes.some(node => node.kind !== 'agent' && node.appearance?.asset === 'luma/tram-station')
  const layoutKey = hasStops ? JSON.stringify(nodes.map(node => [node.id, node.kind, node.name, node.position, node.appearance?.asset, node.appearance?.rotation, node.appearance?.layout])) : ''
  const waterKey = JSON.stringify(water)
  const grounds = useMemo(() => existing ?? (hasStops ? campusLayout(nodes, landscape, water) : undefined), [existing, layoutKey, landscape, waterKey])
  const lines = outdoor ? grounds?.tramLines : undefined
  const lineKey = JSON.stringify(lines)
  const services = useMemo(() => (lines ?? []).map(createCampusTram), [scope, lineKey])
  const lastStatus = useRef('')
  function report() {
    const next = JSON.stringify(services.map(service => service.status))
    if (next === lastStatus.current) return
    lastStatus.current = next
    refresh()
  }
  const controller: CampusTramController | undefined = services.length ? { services, report } : undefined
  const service = services.find(item => item.line.id === chosen) ?? services[0]
  return { hasStops, grounds, controller, services, service, setChosen, report }
}

const phaseText: Record<TramStatus['phase'], string> = {
  parked: 'Doors open at ', closing: 'Closing doors for ', travelling: 'Travelling to ', opening: 'Opening doors at ', boarding: 'Boarding at ',
}

export function CampusTram({ tram, disabled = false, focus }: { tram: ReturnType<typeof useCampusTram>; disabled?: boolean; focus: (id: string) => void }) {
  const { service, services, hasStops, setChosen, report } = tram
  if (!hasStops) return null
  const status = service?.status
  return <section className="campus-tram" aria-label="Campus tram">
    <h2>Campus tram</h2>
    {!service || !status ? <p>Align two stations on a clear straight track on the same floor.</p> : <>
      {services.length > 1 ? <label>Line<select value={service.line.id} onChange={event => setChosen(event.target.value)}>
        {services.map(({ line }) => <option key={line.id} value={line.id}>{line.ends.map(end => end.name).join(' ↔ ')}</option>)}
      </select></label> : <p>{service.line.ends.map(end => end.name).join(' ↔ ')}</p>}
      <output aria-live="polite">{phaseText[status.phase]}{status.stop}</output>
      <footer>
        <button type="button" disabled={disabled || status.keepingService} onClick={() => { service.run(); report() }}>Run tram</button>
        <button type="button" className="quiet" disabled={!status.keepingService} onClick={() => { service.park(); report() }}>Park at next stop</button>
        <button type="button" className="quiet" disabled={disabled} onClick={() => focus(service.stopId)}>Focus tram stop</button>
      </footer>
    </>}
  </section>
}
