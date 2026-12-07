import { useState } from 'react'
import { findGalleryAssets, galleryGroupLabels } from '../shared/luma-gallery.js'
import type { GalleryEntry, GalleryGroup } from '../shared/luma-gallery.js'
import { galleryAssetUrl } from './luma-gallery-preview.js'
import { LumaAssetPreview } from './LumaAssetPreview.js'
import { Modal } from './Modal.js'

const page = 24

export function LumaAssetGallery({ close, action, apply }: {
  close: () => void
  action: (entry: GalleryEntry) => string | undefined
  apply: (entry: GalleryEntry) => Promise<boolean>
}) {
  const [query, setQuery] = useState('')
  const [group, setGroup] = useState<GalleryGroup>('all')
  const [selected, setSelected] = useState('')
  const [visible, setVisible] = useState(page)
  const [applying, setApplying] = useState(false)
  const [failed, setFailed] = useState(false)
  const matches = findGalleryAssets(group, query)
  const entry = matches.find(item => item.id === selected) ?? matches[0]
  const placement = entry && action(entry)
  async function useAsset() {
    if (!entry || applying) return
    setApplying(true)
    setFailed(false)
    try { if (!await apply(entry)) setFailed(true) }
    catch { setFailed(true) }
    finally { setApplying(false) }
  }
  return <Modal title="LUMA asset library" close={close} wide>
    <div className="luma-gallery">
      <section className="luma-gallery-browser" aria-label="Browse LUMA assets">
        <div className="luma-gallery-filters">
          <label>Find an asset<input autoFocus type="search" placeholder="Search by name" value={query} onChange={event => {
            setQuery(event.currentTarget.value); setVisible(page); setFailed(false)
          }} /></label>
          <label>Category<select value={group} onChange={event => {
            setGroup(event.currentTarget.value as GalleryGroup); setVisible(page); setFailed(false)
          }}>
            {Object.entries(galleryGroupLabels).map(([key, name]) => <option key={key} value={key}>{name}</option>)}
          </select></label>
        </div>
        <small className="luma-gallery-count" role="status">{matches.length} {matches.length === 1 ? 'asset' : 'assets'}</small>
        <div className="luma-gallery-grid" aria-label="Matching assets">
          {matches.slice(0, visible).map(item => <button key={item.id} type="button" className="quiet"
            aria-label={'Preview ' + item.name} aria-pressed={entry?.id === item.id}
            onClick={() => { setSelected(item.id); setFailed(false) }}>
            <img src={galleryAssetUrl(item.thumbnail)} alt="" width={360} height={248} loading="lazy" />
            <strong>{item.name}</strong>
          </button>)}
        </div>
        {matches.length > visible && <button className="quiet" type="button" onClick={() => setVisible(visible + page)}>Show more assets</button>}
      </section>
      {entry ? <section className="luma-gallery-detail" aria-label="Asset details">
        <header><h3>{entry.name}</h3><small>{entry.category ?? galleryGroupLabels[entry.group]}</small></header>
        <LumaAssetPreview entry={entry} />
        {placement && <div className="luma-gallery-apply">
          <button className="primary" type="button" disabled={applying} onClick={() => void useAsset()}>{placement}</button>
          {failed && <p className="error" role="alert">The asset could not be applied. Check the current place and try again.</p>}
        </div>}
      </section> : <div className="luma-gallery-no-results"><p>No assets matched your search.</p></div>}
    </div>
  </Modal>
}
