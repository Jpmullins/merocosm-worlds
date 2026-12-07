import { useEffect,useRef } from 'react'
import { artifactDisplayBlockLimit,artifactDisplayMountBounds,artifactDisplayWidth } from '../shared/world-artifact.js'
import type { WorldArtifactBlock,WorldArtifactDisplay } from '../shared/world-artifact.js'
import { artifactReadoutPixels } from '../shared/artifact-readout.js'
import type { ArtifactReadout } from '../shared/artifact-readout.js'
import { paintArtifactReadout } from './artifact-display.js'

const label = (block:WorldArtifactBlock)=>'label' in block ? block.label : block.text.slice(0,54)

export function WorldDisplayEditor({ blocks,display,defaultMount,onChange }:{
  blocks:WorldArtifactBlock[];display?:WorldArtifactDisplay;onChange:(next:WorldArtifactDisplay|undefined)=>void
  defaultMount:()=>NonNullable<WorldArtifactDisplay['at']>
}) {
  const defaultBlock = blocks.find(block=>block.type==='chart')??blocks.find(block=>block.type==='metric')??blocks[0]
  const hasChart = display?.blocks.some(id=>blocks.some(block=>block.id===id && block.type==='chart'))
  const addable = blocks.find(block=>!display?.blocks.includes(block.id) && (!hasChart || block.type!=='chart'))
  return <details className="artifact-editor-section world-display-editor">
    <summary>World display</summary>
    <label className="artifact-editor-check"><input type="checkbox" checked={!!display} onChange={event=>
      onChange(event.currentTarget.checked && defaultBlock ? { blocks:[defaultBlock.id] } : undefined)}/>
      Show a live readout on the object
    </label>
    {display && <div className="world-display-fields">
      {display.blocks.map((id,index)=>{
        const other = display.blocks.filter(block=>block!==id)
        const chartElsewhere = blocks.some(block=>block.type==='chart' && other.includes(block.id))
        return <div className="artifact-editor-option" key={index}>
          <label>Displayed block {index+1}<select value={id} onChange={event=>{
            const next = event.currentTarget.value
            onChange({ ...display,blocks:display.blocks.map((entry,at)=>at===index ? next : entry) })
          }}>
            {blocks.filter(block=>!other.includes(block.id) && (!chartElsewhere || block.type!=='chart')).map(block=>
              <option key={block.id} value={block.id}>{label(block)}</option>)}
          </select></label>
          <button type="button" className="quiet" aria-label={`Remove displayed block ${index+1}`} disabled={display.blocks.length===1}
            onClick={()=>onChange({ ...display,blocks:other })}>Remove</button>
        </div>
      })}
      <button type="button" className="quiet" disabled={!addable || display.blocks.length>=artifactDisplayBlockLimit}
        onClick={()=>{ if (addable) onChange({ ...display,blocks:[...display.blocks,addable.id] }) }}>Add displayed block</button>
      <label>Display width (m)<input type="number" min=".5" max="3" step=".05"
        value={display.width===undefined ? artifactDisplayWidth : Number.isFinite(display.width) ? display.width : ''}
        onChange={event=>onChange({ ...display,width:event.currentTarget.valueAsNumber })}/></label>
      <label className="artifact-editor-check"><input type="checkbox" checked={!!display.at} onChange={event=>
        onChange({ ...display,at:event.currentTarget.checked ? defaultMount() : undefined })}/>Set mount position</label>
      {display.at && <div className="asset-vector">{['Mount X','Mount height','Mount depth'].map((axis,index)=>
        <label key={axis}>{axis} (m)<input type="number" step=".05" min={artifactDisplayMountBounds[index][0]} max={artifactDisplayMountBounds[index][1]}
          value={Number.isFinite(display.at?.[index]) ? display.at![index] : ''} onChange={event=>{
            const at:NonNullable<WorldArtifactDisplay['at']> = [...display.at!]
            at[index]=event.currentTarget.valueAsNumber
            onChange({ ...display,at })
          }}/></label>)}</div>}
    </div>}
  </details>
}

export function WorldDisplayPreview({ frame }:{ frame:ArtifactReadout }) {
  const canvas = useRef<HTMLCanvasElement>(null)
  useEffect(()=>{
    const context = canvas.current?.getContext('2d')
    if (context) paintArtifactReadout(context,frame)
  },[frame])
  return <figure className="world-display-preview">
    <figcaption>World display preview</figcaption>
    <canvas ref={canvas} width={artifactReadoutPixels} height={frame.pixels} role="img" aria-label={`World display for ${frame.title}`}/>
  </figure>
}
