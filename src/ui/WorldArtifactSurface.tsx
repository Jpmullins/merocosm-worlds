import { createContext, Fragment, useContext, useEffect, useMemo, useRef, useState } from 'react'
import type { FC, ReactNode } from 'react'
import { A2uiSurface, createComponentImplementation } from '@a2ui/react'
import type { ReactA2uiComponentProps } from '@a2ui/react'
import { Catalog, MessageProcessor } from '@a2ui/web_core'
import type { ComponentApi } from '@a2ui/web_core'
import { z } from 'zod/v3'
import { ZodError } from 'zod'
import { applyArtifactInputs,artifactBarPosition,artifactChartScale,chartValues } from '../shared/world-artifact.js'
import type { ArtifactInputChanges,WorldArtifact,WorldArtifactBlock } from '../shared/world-artifact.js'
import { formatReadingValue,readingMetrics } from '../shared/world-readings.js'
import type { GeneratedObject } from '../shared/generated-design.js'
import { writeWorldArtifact,writeWorldObject } from '../shared/world-object-file.js'
import { download } from './download.js'
import { useArtifactSignals } from './world-readings-store.js'
import type { ArtifactReadings } from './world-readings-store.js'

const catalogId = 'urn:merocosm:a2ui:world-artifact:1'
const surfaceId = 'world-artifact'
const Actions = createContext<{
  write:(id:string,value:string,initial:string)=>void
  toggle:(id:string,done:boolean)=>void
  draft:ReadonlyMap<string,string>
  disabled:boolean
}>({ write:()=>undefined,toggle:()=>undefined,draft:new Map(),disabled:true })
const Runtime = createContext<{ artifact:WorldArtifact;readings?:ArtifactReadings }|undefined>(undefined)

function component<Props>(name:string,schema:unknown,render:FC<{ props:Props;buildChild:(id:string)=>ReactNode }>) {
  return createComponentImplementation({ name,schema:schema as ComponentApi['schema'] },render as FC<ReactA2uiComponentProps<unknown>>)
}

const fieldProps = { keyId:z.string(),label:z.string() }
type CheckProps = { keyId:string;label:string;done:boolean }
function Check({ keyId,label,done }:CheckProps) {
  const { toggle,disabled } = useContext(Actions)
  return <label className="world-artifact-check" data-artifact-input={keyId}>
    <input type="checkbox" checked={done} disabled={disabled} onChange={event=>toggle(keyId,event.currentTarget.checked)}/>
    {label}
  </label>
}

type InputProps = Pick<WorldArtifactBlock,'id'> & { label:string } & (
  { kind:'NumberInput';value:number;min:number;max:number;step?:number;unit?:string }
  | { kind:'ChoiceInput';value:string;options:{ id:string;label:string }[] }
  | { kind:'NotesInput';value:string }
)
function Input(props:InputProps) {
  const { draft,write,disabled } = useContext(Actions)
  const initial = String(props.value)
  const value = draft.get(props.id) ?? initial
  const change = (event:{currentTarget:{value:string}})=>write(props.id,event.currentTarget.value,initial)
  return <label className="world-artifact-input" data-artifact-input={props.id}>
    {props.label}
    {props.kind==='NumberInput' && <div>
      <input type="number" min={props.min} max={props.max} step={props.step??'any'} value={value} disabled={disabled} onChange={change}/>
      {props.unit && <span className="world-artifact-unit">{props.unit}</span>}
    </div>}
    {props.kind==='ChoiceInput' && <select value={value} disabled={disabled} onChange={change}>
      {props.options.map(option=><option key={option.id} value={option.id}>{option.label}</option>)}
    </select>}
    {props.kind==='NotesInput' && <textarea rows={3} maxLength={2000} value={value} disabled={disabled} onChange={change}/>}
  </label>
}

function LiveReading({ keyId }:{keyId:string}) {
  const runtime = useContext(Runtime)
  const reading = runtime?.artifact.blocks.find(block=>block.id===keyId && block.type==='reading')
  const read = useArtifactSignals(runtime?.readings,!!reading)
  if (reading?.type!=='reading') return null
  const value = read(reading.source)
  return <dl className="world-artifact-metric" data-live-reading={keyId}>
    <dt>{reading.label}</dt>
    <dd data-reading-value={value} aria-label={value===undefined ? 'Live reading unavailable' : undefined}>
      {formatReadingValue(value,readingMetrics[reading.source.metric].unit)}
    </dd>
  </dl>
}

function Chart({ keyId }:{keyId:string}) {
  const runtime = useContext(Runtime)
  const chart = runtime?.artifact.blocks.find(block=>block.id===keyId && block.type==='chart')
  const live = !!chart && chart.type==='chart' && chart.bars.some(bar=>'input' in bar &&
    runtime?.artifact.blocks.some(block=>block.id===bar.input && block.type==='reading'))
  const read = useArtifactSignals(runtime?.readings,live)
  if (!runtime || chart?.type!=='chart') return null
  const bars = chartValues(runtime.artifact,chart,read)
  const scale = artifactChartScale(bars,chart.range)
  return <figure className="world-artifact-chart" aria-label={chart.label}>
    <figcaption>{chart.label}</figcaption>
    <ul>{bars.map(({ label,value },index)=>{
      const { start,length } = artifactBarPosition(value,scale)
      return <li key={index}>
        <span>{label}</span>
        <i aria-hidden="true" className="world-chart-track">
          <b style={{ left:start*100+'%',width:length*100+'%' }}/>
          {scale.min<0 && scale.max>0 && <em style={{left:scale.zero*100+'%'}}/>}
        </i>
        <output data-reading-value={live ? value??undefined : undefined}
          aria-label={value===null ? 'Live reading unavailable' : undefined}>{formatReadingValue(value,chart.unit)}</output>
      </li>
    })}</ul>
  </figure>
}

const catalog = new Catalog(catalogId,'1.0',[
  component<{ children:string[] }>('Column',z.object({ children:z.array(z.string()) }),({ props,buildChild })=>
    <div className="world-artifact-content">{props.children.map(id=><Fragment key={id}>{buildChild(id)}</Fragment>)}</div>),
  component<{ title?:string;columns?:number;children:string[] }>('Section',z.object({
    title:z.string().optional(),columns:z.number().optional(),children:z.array(z.string()),
  }),({ props,buildChild })=><section className="world-artifact-section">
    {props.title && <h3>{props.title}</h3>}
    <div className={props.columns===2?'world-artifact-columns':'world-artifact-content'}>
      {props.children.map(id=><Fragment key={id}>{buildChild(id)}</Fragment>)}
    </div>
  </section>),
  component<{ text:string }>('Text',z.object({ text:z.string() }),({ props })=><p className="world-artifact-text">{props.text}</p>),
  component<{ label:string;value:string }>('Metric',z.object({ label:z.string(),value:z.string() }),({ props })=>
    <dl className="world-artifact-metric"><dt>{props.label}</dt><dd>{props.value}</dd></dl>),
  component<{keyId:string}>('LiveReading',z.object({keyId:z.string()}),({ props })=><LiveReading keyId={props.keyId}/>),
  component<CheckProps>('Check',z.object({ ...fieldProps,done:z.boolean() }),({ props })=><Check {...props}/>),
  component<Omit<Extract<InputProps,{kind:'NumberInput'}>,'id'|'kind'>&{keyId:string}>('NumberInput',z.object({
    ...fieldProps,value:z.number(),min:z.number(),max:z.number(),step:z.number().optional(),unit:z.string().optional(),
  }),({ props })=><Input {...props} id={props.keyId} kind="NumberInput"/>),
  component<Omit<Extract<InputProps,{kind:'ChoiceInput'}>,'id'|'kind'>&{keyId:string}>('ChoiceInput',z.object({
    ...fieldProps,value:z.string(),options:z.array(z.object({id:z.string(),label:z.string()})),
  }),({ props })=><Input {...props} id={props.keyId} kind="ChoiceInput"/>),
  component<Omit<Extract<InputProps,{kind:'NotesInput'}>,'id'|'kind'>&{keyId:string}>('NotesInput',z.object({
    ...fieldProps,value:z.string(),
  }),({ props })=><Input {...props} id={props.keyId} kind="NotesInput"/>),
  component<{keyId:string}>('Chart',z.object({keyId:z.string()}),({ props })=><Chart keyId={props.keyId}/>),
],[])

function compileArtifact(artifact:WorldArtifact) {
  const ids = new Map(artifact.blocks.map((block,index)=>[block.id,'block_'+index]))
  const sections = artifact.sections?.map((section,index)=>({
    id:'section_'+index,component:'Section',title:section.title,columns:section.columns,children:section.blocks.map(id=>ids.get(id)!),
  })) ?? []
  const processor = new MessageProcessor([catalog])
  processor.processMessages([
    { version:'1.0',createSurface:{ surfaceId,catalogId } },
    { version:'1.0',updateComponents:{ surfaceId,components:[
      { id:'root',component:'Column',children:sections.length?sections.map(section=>section.id):[...ids.values()] },
      ...sections,
      ...artifact.blocks.map(block=>{
        const id = ids.get(block.id)!
        if (block.type==='text') return { id,component:'Text',text:block.text }
        if (block.type==='metric') return { id,component:'Metric',label:block.label,value:block.value }
        const keyId = block.id
        if (block.type==='chart') return { id,component:'Chart',keyId }
        if (block.type==='reading') return { id,component:'LiveReading',keyId }
        if (block.type==='check') return { id,component:'Check',keyId,label:block.label,done:block.done }
        const field = { id,keyId,label:block.label,value:block.value }
        if (block.type==='number') return { ...field,component:'NumberInput',min:block.min,max:block.max,step:block.step,unit:block.unit }
        if (block.type==='choice') return { ...field,component:'ChoiceInput',options:block.options }
        return { ...field,component:'NotesInput' }
      }),
    ] } },
  ])
  return processor.model.surfacesMap.get(surfaceId)
}

export function WorldArtifactPreview({ artifact,readings }: { artifact:WorldArtifact;readings?:ArtifactReadings }) {
  const surface = useMemo(()=>compileArtifact(artifact),[artifact])
  return surface && <Runtime.Provider value={{ artifact,readings }}><A2uiSurface surface={surface}/></Runtime.Provider>
}

export function downloadWorldObject(object:GeneratedObject) {
  download(object.design.name+'.world-object.json',writeWorldObject(object),'application/json')
}

export function WorldArtifactSurface({ artifact,object,readings,disabled,save,edit,editMotion,linkCount=0,close }: { artifact:WorldArtifact; object:GeneratedObject;readings?:ArtifactReadings;
  disabled:boolean;save:(changes:ArtifactInputChanges)=>Promise<boolean>;edit?:()=>void;editMotion?:()=>void;linkCount?:number;close?:()=>void }) {
  const surface = useMemo(()=>compileArtifact(artifact),[artifact])
  const [draft,setDraft] = useState<Map<string,string>>(()=>new Map())
  const [error,setError] = useState('')
  const [saving,setSaving] = useState(false)
  const savingRef = useRef(false)
  const title = useRef<HTMLHeadingElement>(null)
  const locked = disabled || saving
  useEffect(() => {
    title.current?.closest('section')?.scrollIntoView({ block: 'nearest' })
    title.current?.focus({ preventScroll: true })
  }, [])

  async function persist(changes:ArtifactInputChanges) {
    if (disabled || savingRef.current) return false
    try {
      applyArtifactInputs(artifact,changes)
    } catch (cause) {
      setError(cause instanceof ZodError ? cause.issues[0]?.message ?? 'Review the artifact inputs.' :
        cause instanceof Error ? cause.message : 'Review the artifact inputs.')
      return false
    }
    savingRef.current = true
    setSaving(true)
    setError('')
    try {
      const saved = await save(changes)
      if (!saved) setError('The artifact changes could not be saved.')
      return saved
    } catch (cause) {
      setError(cause instanceof Error?cause.message:'The artifact changes could not be saved.')
      return false
    } finally { savingRef.current=false; setSaving(false) }
  }

  async function apply() {
    const changes = artifact.blocks.flatMap<ArtifactInputChanges[number]>(block=>{
      const value = draft.get(block.id)
      if (value===undefined) return []
      if (block.type==='number') return [{ id:block.id,value:value.trim()?Number(value):NaN }]
      return [{ id:block.id,value }]
    })
    if (changes.length && await persist(changes)) setDraft(new Map())
  }

  function write(id:string,value:string,initial:string) {
    setError('')
    setDraft(previous=>{
      const next = new Map(previous)
      if (value===initial) next.delete(id)
      else next.set(id,value)
      return next
    })
  }

  return <section className="campus-tram world-artifact-surface" aria-label="World artifact">
    {close && <header><h2 ref={title} tabIndex={-1}>{artifact.title}</h2><button type="button" className="quiet" disabled={saving} onClick={close}>Close</button></header>}
    <Actions.Provider value={{ write,draft,disabled:locked,toggle:(id,value)=>void persist([{id,value}]) }}>
      {surface && <Runtime.Provider value={{ artifact,readings }}><A2uiSurface surface={surface}/></Runtime.Provider>}
    </Actions.Provider>
    {error && <p className="error" role="alert">{error}</p>}
    <footer>
      {draft.size>0 && <button type="button" disabled={locked} onClick={()=>void apply()}>{saving?'Saving…':'Save inputs'}</button>}
      {edit && <button type="button" className="quiet" disabled={locked||draft.size>0} onClick={edit}>Edit artifact</button>}
      {editMotion && <button type="button" className="quiet" disabled={locked||draft.size>0} onClick={editMotion}>
        {linkCount ? `World links (${linkCount})` : 'Link objects'}
      </button>}
      <button type="button" className="quiet" onClick={()=>download(artifact.title+'.world-artifact.json',
        writeWorldArtifact(artifact),'application/json')}>Download JSON</button>
      <button type="button" className="quiet" onClick={()=>downloadWorldObject(object)}>Download 3D object</button>
    </footer>
  </section>
}
