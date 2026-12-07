import { worldAssetUrl } from './world-asset-url.js'
import { lumaAssetFiles } from '../shared/luma-assets.js'
import { useState } from 'react'
import { roomFurnishingCatalog, roomFurnishingIds, roomFurnishingLimit } from '../shared/room-furnishing-catalog.js'
import type { RoomFurnishingAsset } from '../shared/room-furnishing-catalog.js'
import type { RoomFurnishing, RoomFurnishings } from '../shared/society.js'

const thumbnail = (asset: RoomFurnishingAsset) => {
  const path = 'luma-thumbnails/' + lumaAssetFiles[asset].replace(/\.glb$/, '.webp')
  return worldAssetUrl(path).href
}

export function RoomFurnishingEditor({ name, room, selection, placing, disabled, onAdd, onSelect, onPlace, onUpdate, onPreset, onRemove, onSave, onCancel }: {
  name: string
  room: RoomFurnishings
  selection?: string
  placing: boolean
  disabled: boolean
  onAdd: (asset: RoomFurnishingAsset) => void
  onSelect: (id: string) => void
  onPlace: () => void
  onUpdate: (changes: Partial<Pick<RoomFurnishing, 'x' | 'z' | 'rotation' | 'scale'>>) => void
  onPreset: (include: boolean) => void
  onRemove: () => void
  onSave: () => void
  onCancel: () => void
}) {
  const [search, setSearch] = useState('')
  const selected = room.items.find(item => item.id === selection)
  const query = search.trim().toLowerCase()
  const assets = roomFurnishingIds.filter(id => {
    const asset = roomFurnishingCatalog[id]
    return (asset.name + ' ' + asset.category).toLowerCase().includes(query)
  })

  return <section className="room-furnishing-editor" aria-labelledby="room-furnishing-heading">
    <header><h2 id="room-furnishing-heading">Furnish room</h2><small>{name} · Floor {room.floor + 1}</small></header>
    <fieldset disabled={disabled}>
      <label>Search furnishings<input type="search" value={search} onChange={event => setSearch(event.target.value)} placeholder="Search by name or category" /></label>
      <div className="room-furnishing-library" aria-label="Furnishing library">
        {assets.map(id => {
          const item = roomFurnishingCatalog[id]
          return <button className="quiet" key={id} aria-label={'Add ' + item.name} disabled={room.items.length >= roomFurnishingLimit} onClick={() => onAdd(id)}>
            <img src={thumbnail(id)} alt="" width={360} height={248} />
            <strong>{item.name}</strong><small>{item.width.toFixed(2)} m wide</small>
          </button>
        })}
        {!assets.length && <p>No furnishings match your search.</p>}
      </div>
      <label className="room-furnishing-check"><input type="checkbox" checked={room.includePreset} onChange={event => onPreset(event.target.checked)} /> Keep room preset furniture</label>
      <label>Placed furnishings
        <select value={selection ?? ''} onChange={event => onSelect(event.target.value)}>
          <option value="">Select a furnishing</option>
          {room.items.map((item, index) => <option key={item.id} value={item.id}>{index + 1}. {roomFurnishingCatalog[item.asset].name}</option>)}
        </select>
      </label>
      {room.items.length >= roomFurnishingLimit && <small>Floor limit reached ({roomFurnishingLimit} furnishings).</small>}
      {selected && <div className="room-furnishing-transform">
        {(['x', 'z'] as const).map(axis => <label key={axis}>{axis === 'x' ? 'Horizontal position (X)' : 'Depth (Z)'}<input type="number" step="0.1" min="-4.5" max="4.5" key={selected.id + ':' + selected[axis]} defaultValue={selected[axis]} onBlur={event => {
          const value = event.currentTarget.valueAsNumber
          const position = Number.isFinite(value) ? Math.min(4.5, Math.max(-4.5, value)) : selected[axis]
          event.currentTarget.value = String(position)
          if (position !== selected[axis]) onUpdate({ [axis]: position })
        }} onKeyDown={event => { if (event.key === 'Enter') event.currentTarget.blur() }} /></label>)}
        <label>Orientation<select value={selected.rotation} onChange={event => onUpdate({ rotation: Number(event.target.value) })}>
          {[0, 1, 2, 3].map(turn => <option key={turn} value={turn}>{turn * 90}°</option>)}
        </select></label>
        <label>Scale <output>{Math.round(selected.scale * 100)}%</output><input type="range" min=".5" max="2" step=".05" value={selected.scale} onChange={event => onUpdate({ scale: event.target.valueAsNumber })} /></label>
        <div className="room-furnishing-placement">
          <button className="quiet" aria-pressed={placing} onClick={onPlace}>{placing ? 'Cancel floor placement' : 'Place on floor'}</button>
          <button className="quiet" onClick={onRemove}>Remove furnishing</button>
        </div>
        {placing && <small className="room-furnishing-hint" role="status">Click the room floor to place the selected furnishing.</small>}
      </div>}
      <footer><button onClick={onSave}>Save furnishings</button><button className="quiet" onClick={onCancel}>Cancel</button></footer>
    </fieldset>
  </section>
}
