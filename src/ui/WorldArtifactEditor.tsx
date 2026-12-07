import { useRef, useState } from 'react'
import { artifactStand } from '../shared/generated-design.js'
import type { GeneratedDesign,GeneratedMotionInputs } from '../shared/generated-design.js'
import { artifactUsesReadings,unitArtifactInput,worldArtifact } from '../shared/world-artifact.js'
import type { WorldArtifact, WorldArtifactBlock,WorldArtifactDisplay } from '../shared/world-artifact.js'
import { artifactMount,artifactReadout } from '../shared/artifact-readout.js'
import { Modal } from './Modal.js'
import { WorldArtifactPreview } from './WorldArtifactSurface.js'
import { artifactBlockLabels, newArtifactBlock, WorldArtifactBlockEditor } from './WorldArtifactBlockEditor.js'
import { WorldDisplayEditor,WorldDisplayPreview } from './WorldDisplayEditor.js'
import type { SiteLayout } from '../shared/society.js'
import { useArtifactSignals } from './world-readings-store.js'
import type { ArtifactReadings } from './world-readings-store.js'
import { readingChoices } from './world-reading-options.js'

type Section = { id:string; title:string; columns:1|2; blocks:WorldArtifactBlock[] }
const startingArtifact:WorldArtifact = { title:'World notes',blocks:[{ id:'notes',type:'notes',label:'Notes',value:'' }] }
const noReadingSites:readonly SiteLayout[] = []

function BoundDisplayPreview({ artifact,readings }:{artifact:WorldArtifact;readings?:ArtifactReadings}) {
  const read = useArtifactSignals(readings,artifactUsesReadings(artifact,artifact.display?.blocks))
  const frame = artifactReadout(artifact,read)
  return frame && <WorldDisplayPreview frame={frame}/>
}

function sectionDrafts(artifact:WorldArtifact):Section[] {
  const blocks = new Map(artifact.blocks.map(block=>[block.id,block]))
  return artifact.sections?.map(section=>({
    id:crypto.randomUUID(),title:section.title??'',columns:section.columns??1,
    blocks:section.blocks.map(id=>blocks.get(id)!),
  })) ?? [{ id:crypto.randomUUID(),title:'',columns:1,blocks:artifact.blocks }]
}

export function WorldArtifactEditor({ initial=startingArtifact,initialMotion,animates,slides,lights,linkedInputs,objectSize,readings,readingSites=noReadingSites,dialogTitle='Edit artifact',submitLabel='Save artifact',save,close }: {
  initial?:WorldArtifact; initialMotion?:GeneratedMotionInputs; animates?:boolean; slides?:boolean; lights?:boolean; dialogTitle?:string; submitLabel?:string
  linkedInputs?:readonly string[]
  objectSize?:GeneratedDesign['size']
  readings?:ArtifactReadings;readingSites?:readonly SiteLayout[]
  save:(artifact:WorldArtifact,motion?:GeneratedMotionInputs)=>boolean|Promise<boolean>; close:()=>void
}) {
  const [title,setTitle] = useState(initial.title)
  const [sections,setSections] = useState(()=>sectionDrafts(initial))
  const [selected,setSelected] = useState<string|undefined>(sections[0].blocks[0]?.id)
  const [insertionSection,setInsertionSection] = useState(sections[0].id)
  const [blockType,setBlockType] = useState<WorldArtifactBlock['type']>('text')
  const [motion,setMotion] = useState<GeneratedMotionInputs>(initialMotion??{})
  const [display,setDisplay] = useState<WorldArtifactDisplay|undefined>(initial.display)
  const [error,setError] = useState('')
  const [saving,setSaving] = useState(false)
  const selectedFields = useRef<HTMLFieldSetElement>(null)
  const blocks = sections.flatMap(section=>section.blocks)
  const numbers = blocks.filter(block=>block.type==='number')
  const checks = blocks.filter(block=>block.type==='check')
  const unitInputs = [...checks,...numbers].filter(block=>unitArtifactInput(block)!==undefined)
  const block = blocks.find(item=>item.id===selected)
  const sourceSection = sections.find(section=>section.blocks.some(item=>item.id===selected))
  const blockIndex = sourceSection?.blocks.findIndex(item=>item.id===selected) ?? -1
  const usedByChart = blocks.some(item=>item.type==='chart' && item.bars.some(bar=>'input' in bar && bar.input===selected))
  const usedByMotion = !!selected && (Object.values(motion).includes(selected) || linkedInputs?.includes(selected))
  const namedSections = sections.filter(section=>section.blocks.length)
  const showSections = namedSections.length>1 || namedSections.some(section=>section.title.trim() || section.columns===2)
  const parsed = worldArtifact.safeParse({ title,blocks,display,...(showSections && { sections:namedSections.map(section=>({
    title:section.title.trim() || undefined,columns:section.columns,blocks:section.blocks.map(item=>item.id),
  })) }) })
  const readout = parsed.success ? artifactReadout(parsed.data) : undefined

  function changeSection(id:string,change:(section:Section)=>Section) {
    setSections(current=>current.map(section=>section.id===id ? change(section) : section))
  }

  function addBlock() {
    const next = newArtifactBlock(blockType)
    changeSection(insertionSection,section=>({ ...section,blocks:[...section.blocks,next] }))
    setSelected(next.id)
    requestAnimationFrame(()=>selectedFields.current?.scrollIntoView({ block:'nearest' }))
  }

  function moveBlock(destination:string) {
    if (!block || !sourceSection) return
    setSections(current=>current.map(section=>section.id===destination
      ? { ...section,blocks:[...section.blocks,block] }
      : section.id===sourceSection.id ? { ...section,blocks:section.blocks.filter(item=>item.id!==block.id) } : section))
    setInsertionSection(destination)
  }

  function reorder(offset:-1|1) {
    if (!sourceSection) return
    changeSection(sourceSection.id,section=>{
      const entries = [...section.blocks]
      const [moved] = entries.splice(blockIndex,1)
      entries.splice(blockIndex+offset,0,moved)
      return { ...section,blocks:entries }
    })
  }
  function removeBlock(id:string,sectionId:string) {
    changeSection(sectionId,section=>({ ...section,blocks:section.blocks.filter(item=>item.id!==id) }))
    setSelected(undefined)
    setDisplay(current=>{
      if (!current?.blocks.includes(id)) return current
      const next = current.blocks.filter(block=>block!==id)
      return next.length ? { ...current,blocks:next } : undefined
    })
  }

  async function commit() {
    if (saving) return
    if (!parsed.success) {
      const issue = parsed.error.issues[0]
      setError(issue?.message ?? 'Review the artifact fields.')
      return
    }
    setSaving(true)
    setError('')
    try {
      if (await save(parsed.data,Object.values(motion).some(Boolean) ? motion : undefined)) close()
      else setError('The artifact could not be saved.')
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'The artifact could not be saved.')
    } finally { setSaving(false) }
  }

  const sectionName = (section:Section,index:number)=>section.title.trim() || (index===0 ? 'Main' : 'Section '+(index+1))
  const selectedEditor = block && sourceSection && <fieldset className="artifact-editor-selected" key={block.id} ref={selectedFields}>
    <legend>{artifactBlockLabels[block.type]}</legend>
    <WorldArtifactBlockEditor block={block} numbers={blocks.filter(item=>item.type==='number'||item.type==='reading')}
      readingGroups={readingChoices(readingSites,readings?.owner)} update={next=>
      changeSection(sourceSection.id,section=>({ ...section,blocks:section.blocks.map(item=>item.id===next.id ? next : item) }))}/>
    {sections.length>1 && <label>Section<select value={sourceSection.id} onChange={event=>moveBlock(event.currentTarget.value)}>
      {sections.map((section,index)=><option key={section.id} value={section.id}>{sectionName(section,index)}</option>)}
    </select></label>}
    <div className="artifact-editor-actions">
      <button type="button" className="quiet" disabled={blockIndex<=0} onClick={()=>reorder(-1)}>Move up</button>
      <button type="button" className="quiet" disabled={blockIndex>=sourceSection.blocks.length-1} onClick={()=>reorder(1)}>Move down</button>
      <button type="button" className="quiet" disabled={blocks.length<=1 || usedByChart || usedByMotion}
        onClick={()=>removeBlock(block.id,sourceSection.id)}>Remove block</button>
    </div>
    {(usedByChart || usedByMotion) && <small>Update linked charts and motion controls before removing this block.</small>}
  </fieldset>

  return <Modal title={dialogTitle} wide close={()=>{ if (!saving) close() }}>
    <form className="artifact-editor" noValidate onSubmit={event=>{ event.preventDefault();void commit() }}>
      <div className="artifact-editor-columns">
        <fieldset className="artifact-editor-fields" disabled={saving} onChange={()=>setError('')}>
          <label>Artifact title<input autoFocus maxLength={100} value={title} onChange={event=>setTitle(event.currentTarget.value)}/></label>
          <WorldDisplayEditor blocks={blocks} display={display} defaultMount={()=>{
            const artifact = parsed.success ? parsed.data : initial
            return artifactMount(artifact,readout,objectSize??artifactStand(artifact).design.size).at
          }} onChange={setDisplay}/>
          {sections.map((section,index)=><section className="artifact-editor-section" key={section.id}>
            <details>
              <summary>{sectionName(section,index)}</summary>
              <div className="artifact-editor-section-settings">
                <label>Section title<input maxLength={80} value={section.title}
                  onChange={event=>{ const title=event.currentTarget.value;changeSection(section.id,item=>({ ...item,title })) }}/></label>
                <label>Columns<select value={section.columns} onChange={event=>{
                  const columns = event.currentTarget.value==='2' ? 2 : 1
                  changeSection(section.id,item=>({ ...item,columns }))
                }}><option value={1}>One</option><option value={2}>Two</option></select></label>
                {sections.length>1 && !section.blocks.length && <button type="button" className="quiet" onClick={()=>{
                  setSections(current=>current.filter(item=>item.id!==section.id))
                  if (section.id===insertionSection) setInsertionSection(sections.find(item=>item.id!==section.id)!.id)
                }}>Remove empty section</button>}
              </div>
            </details>
            {section.blocks.length>0 && <div className="artifact-editor-block-list" role="group" aria-label={sectionName(section,index)+' blocks'}>
              {section.blocks.map(item=><button type="button" className="quiet" key={item.id} aria-pressed={item.id===selected}
                onClick={()=>{ setSelected(item.id);setInsertionSection(section.id) }}>
                {item.type==='text' ? item.text.slice(0,48) || 'Text' : item.label || artifactBlockLabels[item.type]}
              </button>)}
            </div>}
            {section.id===sourceSection?.id && selectedEditor}
          </section>)}
          <div className="artifact-editor-add">
            {sections.length>1 && <label>Add to<select value={insertionSection} onChange={event=>setInsertionSection(event.currentTarget.value)}>
              {sections.map((section,index)=><option key={section.id} value={section.id}>{sectionName(section,index)}</option>)}
            </select></label>}
            <label>Block type<select value={blockType} onChange={event=>setBlockType(event.currentTarget.value as typeof blockType)}>
              {Object.entries(artifactBlockLabels).map(([value,label])=><option key={value} value={value}>{label}</option>)}
            </select></label>
            <button type="button" className="quiet" disabled={blocks.length>=24} onClick={addBlock}>Add block</button>
            <button type="button" className="quiet" disabled={sections.length>=8} onClick={()=>{
              const id = crypto.randomUUID()
              setSections(current=>[...current,{ id,title:'Section '+(current.length+1),columns:1,blocks:[] }])
              setInsertionSection(id)
              setSelected(undefined)
            }}>Add section</button>
          </div>
          {animates && <fieldset className="artifact-editor-selected">
            <legend>Object motion</legend>
            <label>Run control<select value={motion.enabled??''} onChange={event=>setMotion({ ...motion,enabled:event.currentTarget.value || undefined })}>
              <option value="">Always running</option>
              {checks.map(item=><option key={item.id} value={item.id}>{item.label}</option>)}
            </select></label>
            <label>Speed control<select value={motion.rate??''} onChange={event=>setMotion({ ...motion,rate:event.currentTarget.value || undefined })}>
              <option value="">Authored speed</option>
              {numbers.filter(item=>item.id===motion.rate || (item.min>0 && item.max<=4))
                .map(item=><option key={item.id} value={item.id}>{item.label}</option>)}
            </select></label>
            {slides && <label>Slide position<select value={motion.travel??''}
              onChange={event=>setMotion({ ...motion,travel:event.currentTarget.value || undefined })}>
              <option value="">No local position control</option>
              {unitInputs.map(block=><option key={block.id} value={block.id}>{block.label}</option>)}
            </select></label>}
          </fieldset>}
          {lights && <fieldset className="artifact-editor-selected">
            <legend>Object lighting</legend>
            <label>Lamp brightness<select value={motion.light??''}
              onChange={event=>setMotion({ ...motion,light:event.currentTarget.value || undefined })}>
              <option value="">No local brightness control</option>
              {unitInputs.map(block=><option key={block.id} value={block.id}>{block.label}</option>)}
            </select></label>
          </fieldset>}
        </fieldset>
        <section className="campus-tram world-artifact-surface artifact-editor-preview" aria-label="Artifact preview">
          {readout && parsed.success && <BoundDisplayPreview artifact={parsed.data} readings={readings}/>}
          <small>Preview</small>
          <h3>{title || 'Untitled artifact'}</h3>
          {parsed.success ? <WorldArtifactPreview artifact={parsed.data} readings={readings}/> : <p>Review the field values to update the preview.</p>}
        </section>
      </div>
      {error && <p role="alert" className="error">{error}</p>}
      <footer className="modal-footer">
        <button type="button" className="quiet" disabled={saving} onClick={close}>Cancel</button>
        <button className="primary" type="submit" disabled={saving}>{saving ? 'Saving…' : submitLabel}</button>
      </footer>
    </form>
  </Modal>
}
