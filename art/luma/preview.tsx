import { createRoot } from 'react-dom/client'
import { useState } from 'react'
import { OrganizationMap } from '../../src/ui/OrganizationMap'
import { societyNode } from '../../src/shared/society'
import type { SiteLayout } from '../../src/shared/society'
import type { WorldHandoff } from '../../src/shared/world-work'
import { FlightPatternPicker, FlightWeatherPicker, SurveyRelayControls, SurveyTeamStatus, useCampusSurvey } from '../../src/ui/CampusSurvey'
import { CampusTram, useCampusTram } from '../../src/ui/CampusTram'

const yardPosition = { x: 28, z: 12, floor: 0 }
const buildings = [
  societyNode.parse({ id: 'research', name: 'Field lab', kind: 'team', appearance: { asset: 'luma/research-hall', roomStyle: 'habitat-lab' }, position: { x: -11, z: 3, floor: 0 } }),
  societyNode.parse({ id: 'studio', name: 'Game studio', kind: 'company', appearance: { asset: 'luma/studio-hall', roomStyle: 'habitat' }, position: { x: 11, z: 3, floor: 0 } }),
  societyNode.parse({ id: 'commons', name: 'Review commons', kind: 'council', appearance: { asset: 'luma/commons-hall', roomStyle: 'habitat-review' }, position: { x: 0, z: -12, floor: 0 } }),
  societyNode.parse({ id: 'greenhouse', name: 'Growing house', kind: 'team', appearance: { asset: 'luma/greenhouse' }, position: { x: -20, z: -15, floor: 0 } }),
  societyNode.parse({ id: 'depot', name: 'Supply depot', kind: 'team', appearance: { asset: 'luma/supply-depot' }, position: { x: 0, z: 12, floor: 0 } }),
  societyNode.parse({ id: 'observatory', name: 'Sky observatory', kind: 'team', appearance: { asset: 'luma/observatory' }, position: { x: 20, z: -15, floor: 0 } }),
  societyNode.parse({ id: 'flight-yard', name: 'Flight yard', kind: 'team', appearance: { asset: 'luma/flight-hangar' }, position: yardPosition }),
]
const campusPlaces = [...buildings,
  societyNode.parse({ id: 'field-outpost', name: 'West field outpost', kind: 'team', appearance: { asset: 'luma/field-outpost' }, position: { x: -32, z: -13, floor: 0 } }),
  societyNode.parse({ id: 'greenway-platform', name: 'Greenway', kind: 'team', appearance: { asset: 'luma/tram-station', rotation: 3 }, position: { x: -20, z: 30, floor: 0 } }),
  societyNode.parse({ id: 'yard-platform', name: 'Flight yard gate', kind: 'team', appearance: { asset: 'luma/tram-station', rotation: 3 }, position: { x: 18, z: 30, floor: 0 } }),
]
const siteKit: SiteLayout[] = [{ floor: 0, items: [
  { id: 'power', asset: 'luma/field-power-bank', x: 39, z: 6, rotation: 0 },
  { id: 'recover', asset: 'luma/water-recovery', x: -24, z: -21, rotation: 1 },
  { id: 'spares', asset: 'luma/spares-locker', x: 22, z: 4, rotation: 3 },
  { id: 'signal', asset: 'luma/mesh-relay-mast', x: -38, z: -9, rotation: 0 },
  { id: 'shade', asset: 'luma/field-rest-shelter', x: 10, z: 25, rotation: 0 },
  { id: 'status', asset: 'luma/campus-status-pylon', x: -9, z: 27, rotation: 1 },
] }]
const agent = (id: string, name: string, parentId: string, x: number, z: number, role: 'author' | 'reviewer') => societyNode.parse({
  id, name, parentId, kind: 'agent', position: { x, z, floor: 0 },
  agent: { role, providerId: 'preview', family: 'preview', instruction: 'Demonstration character' },
})
const rooms = new Map([
  ['research', [agent('researcher', 'Research lead', 'research', .3, 1.8, 'author')]],
  ['studio', [agent('developer', 'Game developer', 'studio', -3.4, 1.2, 'author'), agent('producer', 'Producer', 'studio', 3.4, 1.2, 'author')]],
  ['commons', [agent('reviewer', 'Release reviewer', 'commons', 3.5, 1.4, 'reviewer')]],
  ['greenhouse', [agent('grower', 'Cultivation lead', 'greenhouse', .3, 1.8, 'author')]],
  ['depot', [agent('dispatcher', 'Dispatch coordinator', 'depot', .3, 1.8, 'author')]],
  ['observatory', [agent('astronomer', 'Observation lead', 'observatory', .3, 1.8, 'author')]],
  ['flight-yard', [agent('flight-operator', 'Flight yard operator', 'flight-yard', .3, 1.8, 'author')]],
])
const heights = new Map([['research', 5.9], ['studio', 5.0], ['commons', 5.1], ['greenhouse', 3.62], ['depot', 3.64], ['observatory', 4.0], ['flight-yard', 3.92]])
const statusText = {
  ready: '12 drones ready on the pads',
  launch: 'Launching',
  survey: 'Surveying the campus',
  return: 'Returning to the flight yard',
  charge: 'Recharging on the pads',
  complete: 'Survey complete. 12 drones ready',
}

function Preview() {
  const [room, setRoom] = useState<string>()
  const [selected, setSelected] = useState<string>()
  const [handoffs, setHandoffs] = useState<WorldHandoff[]>()
  const [statuses, setStatuses] = useState(() => new Map<string, string>())
  const survey = useCampusSurvey(campusPlaces, heights, 'garden', 'preview-campus', !room)
  const tram = useCampusTram(campusPlaces, 'garden', 'preview-campus', !room, survey.grounds)
  const { stage } = survey.status
  const reasons = survey.status.groups?.map(group => group.returnReason) ?? [survey.status.returnReason]
  const returnReason = reasons.includes('recall') ? 'recall' : reasons.includes('reserve') ? 'reserve' : undefined
  const flightStatus = stage === 'complete' && returnReason === 'recall' ? 'Fleet recalled. 12 drones ready'
    : stage === 'complete' && returnReason === 'reserve' ? 'Fleet recharged after returning on reserve' : statusText[stage]
  const place = buildings.find(node => node.id === room)
  const enter = (id?: string) => {
    if (id && !rooms.has(id)) return
    setRoom(id)
    setSelected(undefined)
    setStatuses(new Map())
  }
  const sample = rooms.get(room ?? '')?.find(person => person.id === selected) ?? rooms.get(room ?? '')?.[0]
  const working = sample && statuses.get(sample.id) === 'running'
  const inspecting = room === 'flight-yard'
  const scopeRoom = place ? { ...place, position: { x: 0, z: 0, floor: 0 } } : undefined
  return <>
    <header><h1>LUMA campus</h1><nav aria-label="Campus locations">
      <button type="button" aria-pressed={!room} onClick={() => enter()}>Campus</button>
      {buildings.map(building => <button key={building.id} type="button" aria-pressed={room === building.id}
        onClick={() => enter(building.id)}>{building.name}</button>)}
    </nav></header>
    {!room && <div className="sample-flights preview-tools">
      <nav aria-label="Sample deliveries">
        <button type="button" onClick={() => setHandoffs([{ fromPlaceId: 'research', toPlaceId: 'studio', kind: 'brief' }])}>Send sample brief</button>
        <button type="button" onClick={() => setHandoffs([{ fromPlaceId: 'studio', toPlaceId: 'research', kind: 'delivery' }])}>Return sample build</button>
        <button type="button" onClick={() => setHandoffs([{ fromPlaceId: 'depot', toPlaceId: 'research', kind: 'delivery' }])}>Send service rover</button>
      </nav>
      <div className="survey-controls" role="group" aria-label="Campus survey">
        <FlightPatternPicker survey={survey} disabled={stage !== 'ready' && stage !== 'complete'} />
        <FlightWeatherPicker survey={survey} disabled={stage !== 'ready' && stage !== 'complete'} />
        <button type="button" disabled={!survey.canLaunch || (stage !== 'ready' && stage !== 'complete')}
          onClick={() => survey.run()}>Run survey</button>
        <button type="button" disabled={!survey.recallAvailable} onClick={() => survey.run(true)}>Recall fleet</button>
        <output aria-live="polite">{survey.windHold ? 'Wind hold' : survey.status.relay?.interrupted ? flightStatus :
          stage === 'ready' || stage === 'complete' ? `${survey.aircraft} drones ready on the pads` : flightStatus}{survey.status.target && ' · ' + survey.status.target}</output>
      </div>
      <SurveyTeamStatus status={survey.status} />
      <SurveyRelayControls survey={survey} />
      <CampusTram tram={tram} />
    </div>}
    {sample && <nav className="sample-flights" aria-label="Sample crew actions">
      <button type="button" disabled={working} onClick={() => setStatuses(new Map([[sample.id, 'running']]))}>{inspecting ? 'Inspect drone' : 'Start sample ' + (sample.agent?.role === 'reviewer' ? 'review' : 'work')}</button>
      <button type="button" disabled={!working} onClick={() => setStatuses(new Map([[sample.id, 'complete']]))}>{inspecting ? 'Finish inspection' : 'Finish sample work'}</button>
    </nav>}
    <OrganizationMap nodes={room ? rooms.get(room) ?? [] : campusPlaces} scopeId={room ?? 'luma-campus'} scopeRoom={scopeRoom}
      interior={!!room} landscape="garden" heights={heights} contents={rooms} links={[]} editing={false} statuses={statuses} handoffs={handoffs}
      grounds={tram.grounds ?? survey.grounds} surveyFlight={survey.flight} tram={tram.controller} wind={survey.wind}
      siteLayouts={room ? undefined : siteKit}
      selected={selected} onSelect={setSelected} onEnter={enter} onMove={() => undefined} />
  </>
}
createRoot(document.querySelector('#root')!).render(<Preview />)
