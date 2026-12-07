import type { WorldArtifactBlock } from '../shared/world-artifact.js'
import { readingMetrics } from '../shared/world-readings.js'
import { readingSourceKey } from './world-reading-options.js'
import type { ReadingGroup } from './world-reading-options.js'

export const artifactBlockLabels = {
  text:'Text',metric:'Metric',reading:'Live reading',check:'Checkbox',number:'Numeric input',choice:'Choice',notes:'Notes',chart:'Bar chart',
} satisfies Record<WorldArtifactBlock['type'],string>

export function newArtifactBlock(type:WorldArtifactBlock['type']):WorldArtifactBlock {
  const id = crypto.randomUUID()
  switch (type) {
    case 'text': return { id,type,text:'New text' }
    case 'metric': return { id,type,label:'Metric',value:'0' }
    case 'reading': return { id,type,label:'Moving objects',source:{scope:'site',metric:'moving-routes'} }
    case 'check': return { id,type,label:'Confirm',done:false }
    case 'number': return { id,type,label:'Value',value:1,min:.25,max:2,step:.25 }
    case 'choice': return { id,type,label:'Choose an option',value:'option-a',options:[
      { id:'option-a',label:'Option A' },{ id:'option-b',label:'Option B' },
    ] }
    case 'notes': return { id,type,label:'Notes',value:'' }
    case 'chart': return { id,type,label:'Chart',bars:[{ label:'Value',value:1 }] }
  }
}

type NumericBlock = Extract<WorldArtifactBlock,{type:'number'|'reading'}>
function numericValue(value:number|undefined) {
  return value === undefined || Number.isNaN(value) ? '' : value
}

export function WorldArtifactBlockEditor({ block,numbers,readingGroups,update }: {
  block:WorldArtifactBlock; numbers:NumericBlock[]; readingGroups:ReadingGroup[]; update:(block:WorldArtifactBlock)=>void
}) {
  if (block.type==='text') return <label>Text<textarea rows={3} maxLength={2000} value={block.text}
    onChange={event=>update({ ...block,text:event.currentTarget.value })}/></label>

  const labelLength = block.type==='metric' || block.type==='reading' ? 80 : 160
  const selectedSource = block.type==='reading' ? readingSourceKey(block.source) : undefined
  const readingOptions = readingGroups.flatMap(group=>group.options)
  return <>
    <label>Label<input maxLength={labelLength} value={block.label}
      onChange={event=>update({ ...block,label:event.currentTarget.value })}/></label>
    {block.type==='metric' && <label>Displayed value<input maxLength={90} value={block.value}
      onChange={event=>update({ ...block,value:event.currentTarget.value })}/></label>}
    {block.type==='reading' && <label>Reading source<select value={selectedSource} onChange={event=>{
      const option = readingOptions.find(option=>readingSourceKey(option.source)===event.currentTarget.value)
      if (option) update({ ...block,source:option.source,
        label:block.label===readingMetrics[block.source.metric].label ? readingMetrics[option.source.metric].label : block.label })
    }}>
      {!readingOptions.some(option=>readingSourceKey(option.source)===selectedSource) &&
        <option value={selectedSource}>Saved source · {readingMetrics[block.source.metric].label}</option>}
      {readingGroups.map((group,index)=><optgroup key={index} label={group.label}>
        {group.options.map(({source,label})=><option key={readingSourceKey(source)} value={readingSourceKey(source)}>{label}</option>)}
      </optgroup>)}
    </select></label>}
    {block.type==='check' && <label className="artifact-editor-check"><input type="checkbox" checked={block.done}
      onChange={event=>update({ ...block,done:event.currentTarget.checked })}/>Checked</label>}
    {block.type==='number' && <div className="artifact-number-fields">
      {([['Value','value'],['Minimum','min'],['Maximum','max'],['Step','step']] as const).map(([caption,key])=>
        <label key={key}>{caption}<input type="number" step="any" value={numericValue(block[key])}
          onChange={event=>update({ ...block,[key]:key==='step' && !event.currentTarget.value ? undefined : event.currentTarget.valueAsNumber })}/></label>)}
    </div>}
    {(block.type==='number'||block.type==='chart') && <label>Unit<input maxLength={12} value={block.unit??''}
      onChange={event=>update({ ...block,unit:event.currentTarget.value || undefined })}/></label>}
    {block.type==='notes' && <label>Saved notes<textarea rows={3} maxLength={2000} value={block.value}
      onChange={event=>update({ ...block,value:event.currentTarget.value })}/></label>}
    {block.type==='choice' && <>
      {block.options.map((option,index)=><div className="artifact-editor-option" key={option.id}>
        <label>Option {index+1}<input maxLength={80} value={option.label} onChange={event=>{
          const label = event.currentTarget.value
          update({ ...block,options:block.options.map(item=>item.id===option.id ? { ...item,label } : item) })
        }}/></label>
        <button type="button" className="quiet" disabled={block.options.length<=2} aria-label={`Remove option ${index+1}`}
          onClick={()=>{
            const options = block.options.filter(item=>item.id!==option.id)
            update({ ...block,options,value:block.value===option.id ? options[0].id : block.value })
          }}>Remove</button>
      </div>)}
      <button className="quiet" type="button" disabled={block.options.length>=12} onClick={()=>
        update({ ...block,options:[...block.options,{ id:crypto.randomUUID(),label:'New option' }] })}>Add option</button>
      <label>Selected option<select value={block.value} onChange={event=>update({ ...block,value:event.currentTarget.value })}>
        {block.options.map(option=><option key={option.id} value={option.id}>{option.label}</option>)}
      </select></label>
    </>}
    {block.type==='chart' && <>
      <label>Chart scale<select value={block.range ? 'fixed' : 'auto'} onChange={event=>
        update({ ...block,range:event.currentTarget.value==='fixed' ? { min:0,max:100 } : undefined })}>
        <option value="auto">Fit values</option><option value="fixed">Fixed range</option>
      </select></label>
      {block.range && <div className="artifact-number-fields">
        {(['min','max'] as const).map(key=><label key={key}>{key==='min' ? 'Scale minimum' : 'Scale maximum'}
          <input type="number" step="any" value={numericValue(block.range?.[key])} onChange={event=>
            update({ ...block,range:{ ...block.range!,[key]:event.currentTarget.valueAsNumber } })}/>
        </label>)}
      </div>}
      {block.bars.map((bar,index)=>{
        const replace = (next:typeof bar)=>{
          update({ ...block,bars:block.bars.map((item,at)=>at===index ? next : item) })
        }
        return <fieldset className="artifact-editor-bar" key={index}>
          <legend>Bar {index+1}</legend>
          <label>Bar label<input maxLength={80} value={bar.label} onChange={event=>replace({ ...bar,label:event.currentTarget.value })}/></label>
          <label>Bar source<select value={'input' in bar ? bar.input : ''} onChange={event=>
            replace(event.currentTarget.value ? { label:bar.label,input:event.currentTarget.value } : { label:bar.label,value:1 })}>
            <option value="">Fixed value</option>
            {numbers.map(input=><option key={input.id} value={input.id}>{input.label}</option>)}
          </select></label>
          {'value' in bar && <label>Bar value<input type="number" step="any" value={numericValue(bar.value)}
            onChange={event=>replace({ ...bar,value:event.currentTarget.valueAsNumber })}/></label>}
          <button type="button" className="quiet" disabled={block.bars.length<=1} aria-label={`Remove bar ${index+1}`}
            onClick={()=>update({ ...block,bars:block.bars.filter((_,at)=>at!==index) })}>Remove</button>
        </fieldset>
      })}
      <button type="button" className="quiet" disabled={block.bars.length>=8}
        onClick={()=>update({ ...block,bars:[...block.bars,{ label:'New bar',value:0 }] })}>Add bar</button>
    </>}
  </>
}
