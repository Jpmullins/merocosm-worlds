import { worldAssetUrl } from './world-asset-url.js'
import { useEffect, useRef, useState } from 'react'
import { artifactStand,generateObjectFromBrief,generatedObject } from '../shared/generated-design.js'
import type { GeneratedAssembly,GeneratedObject } from '../shared/generated-design.js'
import { roomObjectHalfWidth } from '../shared/generated-room.js'
import type { WorldArtifact } from '../shared/world-artifact.js'
import { readWorldObject,worldFileByteLimit } from '../shared/world-object-file.js'
import { resolveSiteFinish, siteFinishPalette, siteKit, siteKitIds } from '../shared/luma-site-kit.js'
import type { SiteKitAsset } from '../shared/luma-site-kit.js'
import { sitePresetIds, sitePresets } from '../shared/luma-site-presets.js'
import type { SitePresetId, SiteTurn } from '../shared/luma-site-presets.js'
import type { SiteLayout, SiteProp } from '../shared/society.js'
import { isPackingStation } from '../shared/luma-orchard-packing.js'
import { isNurseryRill } from '../shared/luma-nursery-rill.js'
import { isWalkway } from '../shared/luma-walkways.js'
import { meadowWidths, woodlandWidths } from './luma-meadow-planting.js'
import type { PlantingBrush } from './luma-meadow-planting.js'
import { WorldArtifactEditor } from './WorldArtifactEditor.js'
import type { WorldReadingsStore } from './world-readings-store.js'
import { downloadWorldObject } from './WorldArtifactSurface.js'
import { GeneratedAssetEditor } from './GeneratedAssetEditor.js'
import { fitAssetBounds,newGeneratedPart } from './generated-asset-design.js'

type DesignPlacement = Omit<GeneratedAssembly,'rotation'> & { rotation?:GeneratedAssembly['rotation'] }
export type SitePlacement = DesignPlacement | { asset: SiteKitAsset; rotation?: SiteTurn } | { preset: SitePresetId; rotation: SiteTurn } | { planting: PlantingBrush } | { id: string }
const turns = [0, 1, 2, 3] as const
const thumbnail = (file: string) => {
  const path = 'luma-thumbnails/' + file + '.webp'
  return worldAssetUrl(path).href
}

export function SiteKitEditor({ name, layout, interior=false, selection, placement, placementError, available, disabled, canGenerate, readingStore, readingSites, onDesign, onUpdateObject, onAssetPreview, snapWalkways, onSnapWalkways, onChoose, onChoosePreset, onPlant, onRotatePreset, onRotateAsset, onSelect, onDrop, onMove, onStop, onUpdate, onRemove, onSave, onCancel }: {
  name: string; layout: SiteLayout; selection?: string; placement?: SitePlacement; placementError?: string; available: number; disabled: boolean
  interior?:boolean
  canGenerate:boolean; onDesign:(placement:DesignPlacement)=>void
  onUpdateObject:(object:GeneratedObject)=>void
  readingStore?:WorldReadingsStore;readingSites?:readonly SiteLayout[]
  onAssetPreview:(open:boolean)=>void
  snapWalkways: boolean; onSnapWalkways: (snap: boolean) => void; onRotateAsset: (rotation?: SiteTurn) => void
  onChoose: (asset: SiteKitAsset) => void; onSelect: (id: string) => void; onDrop: (x: number, z: number) => void
  onChoosePreset: (preset: SitePresetId) => void; onRotatePreset: (rotation: SiteTurn) => void
  onPlant: (brush: PlantingBrush) => void
  onMove: () => void; onStop: () => void; onUpdate: (changes: Partial<Pick<SiteProp, 'x' | 'z' | 'rotation' | 'finish'>>) => void
  onRemove: () => void; onSave: () => void; onCancel: () => void
}) {
  const [library, setLibrary] = useState<'layouts' | 'props'>(placement && 'asset' in placement ? 'props' : 'layouts')
  const [generator,setGenerator]=useState(false)
  const [brief,setBrief]=useState('')
  const [note,setNote]=useState('')
  const [designError,setDesignError]=useState('')
  const [artifactEditor,setArtifactEditor] = useState<'new'|GeneratedObject>()
  const [designEditor,setDesignEditor] = useState<{ mode:'new'|'placement'|'placed';object:GeneratedObject }>()
  const previewingDesign = !!designEditor
  useEffect(()=>{
    if (!previewingDesign) return
    onAssetPreview(true)
    return ()=>onAssetPreview(false)
  },[previewingDesign,onAssetPreview])
  const [importError,setImportError] = useState('')
  const [importing,setImporting] = useState(false)
  const worldFile = useRef<HTMLInputElement>(null)
  const [search, setSearch] = useState('')
  const [placedSearch, setPlacedSearch] = useState('')
  const [x, setX] = useState('0'); const [z, setZ] = useState('0')
  const needle = search.trim().toLowerCase()
  const kitItems = siteKitIds.filter(id => (siteKit[id].name + ' ' + siteKit[id].category).toLowerCase().includes(needle))
  const layouts = sitePresetIds.filter(id => sitePresets[id].name.toLowerCase().includes(needle))
  const generated = layout.generated ?? []
  const allPlaced = [...layout.items,...generated]
  const labelFor = (item:SiteProp|GeneratedObject) => 'design' in item ? item.design.name : siteKit[item.asset].name
  const selected = allPlaced.find(item=>item.id===selection)
  const selectedObject = selected && 'design' in selected ? selected : undefined
  const canAnchor = selectedObject && !selectedObject.design.parts.some(part=>part.shape==='terrain') &&
    (selectedObject.terrainAnchor || generated.some(item=>item.design.parts.some(part=>part.shape==='terrain')))
  const fixed = selected && 'asset' in selected ? selected : undefined
  const palette = fixed && siteFinishPalette(fixed.asset)
  const currentFinish = fixed && resolveSiteFinish(fixed.asset,fixed.finish)
  const placed = allPlaced.filter(item=>(labelFor(item)+' '+item.x+' '+item.z).toLowerCase().includes(placedSearch.trim().toLowerCase()))
    .slice(-80)
  const selectionOptions = selected && !placed.includes(selected) ? [...placed, selected] : placed
  const propBrush = placement && 'asset' in placement ? placement : undefined
  const brush = propBrush?.asset
  const presetBrush = placement && 'preset' in placement ? placement : undefined
  const planting = placement && 'planting' in placement ? placement.planting : undefined
  const walkway = brush ? isWalkway(brush) : fixed && placement && 'id' in placement && isWalkway(fixed.asset)
  const movingAsset = brush ?? (placement && 'id' in placement ? fixed?.asset : undefined)
  const rill = movingAsset !== undefined && isNurseryRill(movingAsset)
  const conveyor = movingAsset !== undefined && isPackingStation(movingAsset)
  const placingName = placement && 'design' in placement ? placement.design.name
    : presetBrush ? sitePresets[presetBrush.preset].name : brush && siteKit[brush].name
  function generate() {
    const design=generateObjectFromBrief(brief)
    if (!design) { setDesignError('Describe an orbit sculpture, wayfinding totem, or seed exchange.'); return }
    const artifact:WorldArtifact|undefined=note.trim()?{title:design.name+' notes',blocks:[{type:'text',id:'note',text:note.trim()}]}:undefined
    onDesign({design,artifact})
    setDesignError('')
  }
  function startDesign(assembly?:DesignPlacement) {
    const parts = [newGeneratedPart()]
    const object = generatedObject.parse({ id:'object-preview',x:0,z:0,
      design:{ version:1,name:'New object',finish:'jade',size:fitAssetBounds(parts),parts },...assembly })
    setDesignEditor({ mode:assembly ? 'placement' : 'new',object })
  }
  async function importWorldFile(file:File) {
    setImportError('')
    setImporting(true)
    try {
      if (file.size>worldFileByteLimit) throw new Error('Choose an Merocosm world file under 512 KiB.')
      onDesign(readWorldObject(await file.text()))
      setGenerator(false)
    } catch (cause) {
      setImportError(cause instanceof Error ? cause.message : 'The world file could not be read.')
    } finally { setImporting(false) }
  }
  const dropX = Number(x), dropZ = Number(z)
  const limit = interior ? roomObjectHalfWidth : 10_000
  const coordinatesValid = !!x.trim() && !!z.trim() && Math.abs(dropX) <= limit && Math.abs(dropZ) <= limit
  return <>
    {designEditor && <GeneratedAssetEditor object={designEditor.object} title={designEditor.mode==='new' ? 'New 3D object' : 'Edit 3D object'}
      action={designEditor.mode==='placed' ? 'Apply to layout' : 'Use for placement'}
      disabled={disabled||designEditor.mode!=='placed' && !canGenerate}
      inRoom={interior && designEditor.mode==='placed'}
      apply={object=>{
        if (designEditor.mode==='placed') onUpdateObject(object)
        else {
          const { id:_,x:__,z:___,...assembly } = object
          onDesign(assembly)
          setGenerator(false)
        }
        setDesignEditor(undefined)
      }} close={()=>setDesignEditor(undefined)}/>}
    {artifactEditor && <WorldArtifactEditor initial={artifactEditor==='new' ? undefined : artifactEditor.artifact}
      initialMotion={artifactEditor==='new' ? undefined : artifactEditor.motionInputs}
      readingSites={[...readingSites?.filter(site=>site.floor!==layout.floor)??[],layout]}
      readings={readingStore && { store:readingStore,owner:artifactEditor==='new' ? undefined : { floor:layout.floor,objectId:artifactEditor.id } }}
      objectSize={artifactEditor==='new' ? undefined : artifactEditor.design.size}
      animates={artifactEditor!=='new' && !!(artifactEditor.route || artifactEditor.design.joints?.length)}
      slides={artifactEditor!=='new' && artifactEditor.design.joints?.some(joint=>joint.motion==='slide')}
      lights={artifactEditor!=='new' && !!artifactEditor.design.lights?.length}
      dialogTitle={artifactEditor==='new' ? 'New artifact' : artifactEditor.artifact ? 'Edit artifact' : 'Attach artifact'}
      submitLabel={artifactEditor==='new' ? 'Prepare for placement' : 'Apply to layout'}
      save={(artifact,motionInputs)=>{
        if (disabled) return false
        if (artifactEditor==='new') {
          if (!canGenerate) return false
          onDesign(artifactStand(artifact))
          setGenerator(false)
        } else onUpdateObject(generatedObject.parse({ ...artifactEditor,artifact,motionInputs }))
        return true
      }} close={()=>setArtifactEditor(undefined)}/>}
    <section className="room-furnishing-editor site-kit-editor" aria-labelledby="site-kit-heading">
      <header><h2 id="site-kit-heading">{interior ? 'Room objects' : 'Outdoor kit'}</h2><small>{name} · Floor {layout.floor + 1}</small></header>
    <fieldset disabled={disabled || importing}>
      <div className="site-kit-library-toggle" role="group" aria-label={interior ? 'Room object tools' : 'Outdoor kit library'}>
        {!interior && <>
        <button type="button" className="quiet" aria-pressed={!planting && library === 'layouts'} onClick={() => { if (planting) onStop(); setLibrary('layouts'); setSearch('') }}>Layouts</button>
        <button type="button" className="quiet" aria-pressed={!planting && library === 'props'} onClick={() => { if (planting) onStop(); setLibrary('props'); setSearch('') }}>Individual props</button>
        <button type="button" className="quiet" aria-pressed={planting?.kind === 'meadow'} disabled={!available}
          onClick={() => onPlant(planting?.kind === 'meadow' ? planting : { kind: 'meadow', width: 24 })}>Meadow brush</button>
        <button type="button" className="quiet" aria-pressed={planting?.kind === 'woodland'} disabled={!available}
          onClick={() => onPlant(planting?.kind === 'woodland' ? planting : { kind: 'woodland', width: 40 })}>Woodland brush</button>
        </>}
        <button type="button" className="quiet" aria-pressed={generator}
          onClick={()=>{ onStop(); setGenerator(value=>!value) }}>Generate object</button>
        <button type="button" className="quiet" disabled={!canGenerate} onClick={()=>startDesign()}>New 3D object</button>
        <button type="button" className="quiet" disabled={!canGenerate} onClick={()=>setArtifactEditor('new')}>New artifact</button>
        <button type="button" className="quiet" disabled={!canGenerate} onClick={()=>worldFile.current?.click()}>
          {importing ? 'Reading file…' : 'Import world file'}
        </button>
        <input type="file" hidden ref={worldFile} accept=".json,application/json" aria-label="Merocosm world file"
          onChange={event=>{
            const file = event.currentTarget.files?.[0]
            event.currentTarget.value = ''
            if (file && canGenerate) void importWorldFile(file)
          }}/>
      </div>
      {importError && <p className="error" role="alert">{importError}</p>}
      {generator && <div className="generated-design-form">
        <label>Object brief<input maxLength={360} value={brief} placeholder="An iris orbit sculpture"
          onChange={event=>{setBrief(event.target.value);setDesignError('')}}/></label>
        <label>Attach a world note <textarea maxLength={1200} rows={2} value={note} onChange={event=>setNote(event.target.value)}/></label>
        <button type="button" disabled={!brief.trim()||!canGenerate} onClick={generate}>Generate for placement</button>
        {designError && <p className="error" role="alert">{designError}</p>}
      </div>}
      {!interior && !generator && !planting && !(placement && 'design' in placement) && <>
        <label>{library === 'layouts' ? 'Search layouts' : 'Search outdoor assets'}<input type="search" value={search} onChange={event => setSearch(event.target.value)} /></label>
        {library === 'layouts' ? <div className="room-furnishing-library" aria-label="Outdoor layout library">
          {layouts.map(id => <button type="button" className="quiet" key={id} aria-label={'Choose ' + sitePresets[id].name}
            aria-pressed={presetBrush?.preset === id} disabled={available < sitePresets[id].items.length} onClick={() => onChoosePreset(id)}>
            <img src={thumbnail('layout-' + id)} alt="" width={360} height={248} />
            <strong>{sitePresets[id].name}</strong><small>{sitePresets[id].items.length} props</small>
          </button>)}
          {!layouts.length && <p>No outdoor layouts match your search.</p>}
        </div> : <div className="room-furnishing-library" aria-label="Outdoor asset library">
          {kitItems.map(id => <button type="button" className="quiet" key={id} aria-label={'Choose ' + siteKit[id].name}
            aria-pressed={brush === id} disabled={available <= 0} onClick={() => onChoose(id)}>
            <img src={thumbnail(siteKit[id].file.replace(/\.glb$/, ''))} alt="" width={360} height={248} loading="lazy" />
            <strong>{siteKit[id].name}</strong><small>{siteKit[id].category}</small>
          </button>)}
          {!kitItems.length && <p>No outdoor assets match your search.</p>}
        </div>}
      </>}
      {placement && <div className="site-placement-status">
        <p role="status">{planting ? 'Click the map to plant the open ground inside the outline.'
          : placingName ? `Click the map to place ${placingName}.` : 'Click the map to move the selected prop.'}</p>
        {'design' in placement && <button type="button" className="quiet" onClick={()=>startDesign(placement)}>Edit 3D design</button>}
        {planting && <label>Patch width<select value={planting.width} onChange={event => {
          const index = event.currentTarget.selectedIndex
          onPlant(planting.kind === 'woodland' ? { kind: 'woodland', width: woodlandWidths[index] } : { kind: 'meadow', width: meadowWidths[index] })
        }}>
          {(planting.kind === 'woodland' ? woodlandWidths : meadowWidths).map(width => <option key={width} value={width}>{width} m</option>)}
        </select></label>}
        {presetBrush && <label>Layout orientation<select value={presetBrush.rotation} onChange={event => onRotatePreset(turns[event.currentTarget.selectedIndex])}>
          {turns.map(turn => <option key={turn} value={turn}>{turn * 90}°</option>)}
        </select></label>}
        {walkway && <>
          <label className="site-walkway-snap"><input type="checkbox" checked={snapWalkways} onChange={event => onSnapWalkways(event.currentTarget.checked)} /> Snap walkway ends</label>
          {propBrush && <label>Walkway orientation<select value={propBrush.rotation ?? 'auto'} onChange={event => {
            const { selectedIndex } = event.currentTarget
            onRotateAsset(selectedIndex ? turns[selectedIndex - 1] : undefined)
          }}>
            <option value="auto">{snapWalkways ? 'Match nearby walkway' : 'Default (0°)'}</option>
            {turns.map(turn => <option key={turn} value={turn}>{turn * 90}°</option>)}
          </select></label>}
          {snapWalkways && <small>A mint ring marks the joint before you place it.</small>}
        </>}
        {(rill || conveyor) && <>
          {propBrush && <label>{rill ? 'Rill orientation' : 'Conveyor direction'}<select value={propBrush.rotation ?? 'auto'} onChange={event => {
            const { selectedIndex } = event.currentTarget
            onRotateAsset(selectedIndex ? turns[selectedIndex - 1] : undefined)
          }}>
            <option value="auto">{rill ? 'Match nearby rill' : 'Match nearby conveyor'}</option>
            {turns.map(turn => <option key={turn} value={turn}>{turn * 90}°</option>)}
          </select></label>}
          <small>{rill ? 'A mint ring marks a water connection.' : 'A mint ring marks the conveyor joint.'}</small>
        </>}
        <button type="button" className="quiet" onClick={onStop}>Stop placing</button>
        <details><summary>Place at coordinates</summary>
          <div className="site-coordinates">
            <label>Placement X<input type="number" min={-limit} max={limit} step=".1" value={x} onChange={event => setX(event.target.value)} /></label>
            <label>Placement Z<input type="number" min={-limit} max={limit} step=".1" value={z} onChange={event => setZ(event.target.value)} /></label>
            <button type="button" disabled={!coordinatesValid} onClick={() => onDrop(dropX, dropZ)}>Place here</button>
          </div>
        </details>
        {placementError && <p className="error" role="alert">{placementError}</p>}
      </div>}
      {!interior && !available && <small>This place has reached its outdoor prop limit.</small>}
      {allPlaced.length > 80 && <label>Find placed props<input type="search" value={placedSearch} onChange={event => setPlacedSearch(event.target.value)} placeholder="Search by name or coordinate" /></label>}
      {allPlaced.length > 0 && <label>Placed props<select value={selection ?? ''} onChange={event => onSelect(event.target.value)}>
        <option value="">Select a prop</option>
        {selectionOptions.map(item => <option key={item.id} value={item.id}>{labelFor(item)} · {item.x}, {item.z}</option>)}
      </select></label>}
      {selected && <div className="room-furnishing-transform">
        {(['x', 'z'] as const).map(axis => <label key={axis}>{axis === 'x' ? 'Prop position X' : 'Prop position Z'}<input type="number" step=".1" min={-limit} max={limit} key={selected.id + ':' + selected[axis]} defaultValue={selected[axis]}
          onBlur={event => {
            const value = event.currentTarget.valueAsNumber
            const next = Number.isFinite(value) ? Math.max(-limit, Math.min(limit, value)) : selected[axis]
            if (next !== selected[axis]) onUpdate({ [axis]: next })
            else event.currentTarget.value = String(next)
          }} onKeyDown={event => { if (event.key === 'Enter') event.currentTarget.blur() }} /></label>)}
        <label>Orientation<select value={selected.rotation} onChange={event => onUpdate({ rotation: Number(event.target.value) })}>
          {turns.map(turn => <option key={turn} value={turn}>{turn * 90}°</option>)}
        </select></label>
        {placementError && !placement && <p className="error" role="alert">{placementError}</p>}
        {palette && <label>Prop finish<select value={currentFinish?.id ?? ''} onChange={event => {
          const value = event.currentTarget.value
          onUpdate({ finish: value === palette.options[0].id ? undefined : value })
        }}>
          {palette.options.map(option => <option key={option.id} value={option.id}>{option.name}</option>)}
        </select></label>}
        {selectedObject && canAnchor && <label className="check-row"><input type="checkbox" checked={!!selectedObject.terrainAnchor}
          onChange={event=>onUpdateObject({ ...selectedObject,terrainAnchor:event.currentTarget.checked || undefined })}/>Follow terrain</label>}
        <div className="room-furnishing-placement">
          <button type="button" className="quiet" onClick={onMove}>Move on map</button>
          <button type="button" className="quiet" onClick={onRemove}>Remove prop</button>
          {selectedObject && <>
            <button type="button" className="quiet" disabled={!!placement} onClick={()=>setDesignEditor({ mode:'placed',object:selectedObject })}>Edit 3D design</button>
            <button type="button" className="quiet" onClick={()=>setArtifactEditor(selectedObject)}>
              {selectedObject.artifact ? 'Edit artifact' : 'Attach artifact'}
            </button>
            <button type="button" className="quiet" onClick={()=>downloadWorldObject(selectedObject)}>Download 3D object</button>
          </>}
        </div>
      </div>}
      <footer><button type="button" onClick={onSave}>{interior ? 'Save room objects' : 'Save outdoor layout'}</button><button type="button" className="quiet" onClick={onCancel}>Cancel</button></footer>
    </fieldset>
    </section>
  </>
}
