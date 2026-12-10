import { useMemo, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { LumaAssetGallery, WorldViewport, WorldWalkControls, instantiateWorldScene, readWorldScene, sitePresetIds, sitePresets, stampSitePreset, writeWorldScene } from './index.js'
import type { SceneDocument, SceneNode, WorldWalk } from './index.js'
import { siteKit, sitePropLimit } from './shared/luma-site-kit.js'
import { societyNode } from './shared/society.js'
import { download } from './ui/download.js'
import './worlds.css'
import './preview.css'

type Preset = typeof sitePresetIds[number]
const initialPreset: Preset = 'ribbon-market-court'
const heights = new Map<string, number>()
const statuses = new Map<string, string>()

function presetScene(preset: Preset): SceneDocument {
  const name = sitePresets[preset].name
  const items = stampSitePreset(preset, 0, 0, 0, preset, sitePropLimit)
  if (!items) throw new Error('The preset does not fit in a scene.')
  const root = societyNode.parse({ id: 'world', name, kind: 'community', appearance: {
    layout: 'district', landscape: 'garden', sites: [{ floor: 0, items }],
  } })
  return { name, nodes: [root] }
}

function Preview() {
  const [scene, setScene] = useState(() => presetScene(initialPreset))
  const [preset, setPreset] = useState<Preset | ''>(initialPreset)
  const [entered, setEntered] = useState<string>()
  const [selected, setSelected] = useState<string>()
  const [editing, setEditing] = useState(false)
  const [gallery, setGallery] = useState(false)
  const [walk, setWalk] = useState<WorldWalk>()
  const [notice, setNotice] = useState('')
  const fileInput = useRef<HTMLInputElement>(null)
  const openGeneration = useRef(0)
  const scope = scene.nodes.find(node => node.id === entered) ?? scene.nodes.find(node => !node.parentId)!
  const interior = scope.appearance?.layout === 'room' || scope.appearance?.layout === 'building'
  const children = useMemo(() => {
    const map = new Map<string, SceneNode[]>()
    for (const node of scene.nodes) if (node.parentId) {
      const siblings = map.get(node.parentId) ?? []
      siblings.push(node)
      map.set(node.parentId, siblings)
    }
    return map
  }, [scene.nodes])
  const visible = children.get(scope.id) ?? []
  const sites = interior ? scope.appearance?.roomSites : scope.appearance?.sites

  function replace(next: SceneDocument, nextPreset: Preset | '' = '') {
    setScene(next)
    setPreset(nextPreset)
    setEntered(undefined)
    setSelected(undefined)
    setWalk(undefined)
    setEditing(false)
    setNotice('')
  }

  function enter(id?: string) {
    setEntered(id)
    setSelected(undefined)
    setWalk(undefined)
  }

  function startWalk() {
    setEditing(false)
    setNotice('')
    setWalk({ floor: scope.position?.floor ?? 0, keys: new Set(), buttons: new Set(), suspended: false,
      report: () => {}, unavailable: () => { setWalk(undefined); setNotice('There is no walkable surface in this view.') },
    })
  }

  function addAsset(id: string): boolean {
    if (!Object.hasOwn(siteKit, id) || interior) return false
    const floor = 0
    const current = scope.appearance?.sites ?? []
    const active = current.find(layout => layout.floor === floor) ?? { floor, items: [] }
    if (current.reduce((count, item) => count + item.items.length, 0) >= sitePropLimit) return false
    const placement = `prop-${crypto.randomUUID()}`
    const item = { id: placement, asset: id as keyof typeof siteKit, x: 0, z: 0, rotation: 0 }
    setScene(previous => ({ ...previous, nodes: previous.nodes.map(node => node.id === scope.id ? societyNode.parse({ ...node,
      appearance: { ...node.appearance, sites: [...current.filter(layout => layout.floor !== floor),
        { ...active, items: [...active.items, item] },
      ] },
    }) : node) }))
    setGallery(false)
    return true
  }

  return <main className="preview-shell">
    <header className="preview-header">
      <h1>Merocosm Worlds</h1>
      <div className="preview-file-actions">
        <button type="button" onClick={() => fileInput.current?.click()}>Open scene</button>
        <button type="button" onClick={() => {
          try { download(`${scene.name}.world-scene.json`, writeWorldScene(scene), 'application/json') }
          catch (cause) { setNotice(cause instanceof Error ? cause.message : String(cause)) }
        }}>Export scene</button>
        <input hidden type="file" ref={fileInput} accept=".json,application/json" onChange={event => {
          const file = event.currentTarget.files?.[0]
          event.currentTarget.value = ''
          if (!file) return
          const generation = ++openGeneration.current
          void file.text().then(text => {
            const blueprint = readWorldScene(text)
            if (generation === openGeneration.current) replace(instantiateWorldScene(blueprint, blueprint.title, 'opened-world'))
          }).catch(cause => {
            if (generation === openGeneration.current) setNotice(cause instanceof Error ? cause.message : String(cause))
          })
        }} />
      </div>
    </header>
    <div className="preview-toolbar">
      <label>Scene <select aria-label="Scene" value={preset} onChange={event => {
        const id = event.target.value as Preset
        openGeneration.current++
        replace(presetScene(id), id)
      }}>
        {!preset && <option value="" disabled>{scene.name}</option>}
        {sitePresetIds.map(id => <option key={id} value={id}>{sitePresets[id].name}</option>)}
      </select></label>
      {scope.parentId && <button type="button" onClick={() => enter(scope.parentId)}>Up one level</button>}
      <button type="button" onClick={() => setGallery(true)}>Asset library</button>
      <button type="button" disabled={!visible.length || !!walk} aria-pressed={editing} onClick={() => setEditing(!editing)}>Move places</button>
      {!walk && <button type="button" onClick={startWalk}>Walk at eye level</button>}
    </div>
    {notice && <p role="status" className="preview-notice">{notice}</p>}
    <section className="preview-viewport" aria-label={scope.name}>
      <WorldViewport nodes={visible} scopeId={scope.id} scopeRoom={interior ? scope : undefined}
        interior={interior} landscape={scope.appearance?.landscape ?? 'garden'} contents={children} siteLayouts={sites}
        selected={selected} statuses={statuses} heights={heights} links={[]} editing={editing} worldWalk={walk}
        onSelect={setSelected} onEnter={enter} onMove={(id, position) => {
          setScene(previous => ({ ...previous, nodes: previous.nodes.map(node => node.id === id ? { ...node, position } : node) }))
        }} />
      {walk && <WorldWalkControls walk={walk} stop={() => setWalk(undefined)} />}
    </section>
    {!!visible.length && <nav aria-label="Places in this scene" className="preview-places">
      {visible.map(place => <button type="button" key={place.id} onClick={() => enter(place.id)}>{place.name}</button>)}
    </nav>}
    {gallery && <LumaAssetGallery close={() => setGallery(false)}
      action={entry => !interior && Object.hasOwn(siteKit, entry.id) ? 'Place at scene origin' : undefined}
      apply={async entry => addAsset(entry.id)} />}
  </main>
}

createRoot(document.getElementById('root')!).render(<Preview />)
