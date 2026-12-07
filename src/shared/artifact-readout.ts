import { artifactBarPosition,artifactChartScale,artifactDisplayWidth,chartValues } from './world-artifact.js'
import type { ArtifactDisplayAction,WorldArtifact,WorldArtifactBlock,WorldArtifactDisplay } from './world-artifact.js'
import { formatReadingValue,readingMetrics } from './world-readings.js'
import type { ReadWorldSignal } from './world-readings.js'

type Field = { kind:'field';label:string;value:string;control?:{
  type:'toggle';id:string;checked:boolean
}|{ type:'number';id:string;canDecrease:boolean;canIncrease:boolean }|{ type:'choice';id:string } }
type Copy = { kind:'text';label?:string;text:string }
type Chart = { kind:'chart';label:string;axis:number;bars:{label:string;value:string;start:number;length:number}[] }
type ReadoutRow = Field|Copy|Chart
function readoutRow(artifact:WorldArtifact,block:WorldArtifactBlock,read?:ReadWorldSignal):ReadoutRow {
  switch (block.type) {
    case 'number': return { kind:'field',label:block.label,value:formatReadingValue(block.value,block.unit),
      control:{ type:'number',id:block.id,canDecrease:block.value>block.min,canIncrease:block.value<block.max } }
    case 'choice': return { kind:'field',label:block.label,value:block.options.find(option=>option.id===block.value)!.label,
      control:{ type:'choice',id:block.id } }
    case 'metric': return { kind:'field',label:block.label,value:block.value }
    case 'reading': return { kind:'field',label:block.label,
      value:formatReadingValue(read?.(block.source),readingMetrics[block.source.metric].unit) }
    case 'check': return { kind:'field',label:block.label,value:block.done ? 'Checked' : 'Unchecked',
      control:{ type:'toggle',id:block.id,checked:block.done } }
    case 'notes': return { kind:'text',label:block.label,text:block.value }
    case 'text': return { kind:'text',text:block.text }
    case 'chart': {
      const bars = chartValues(artifact,block,read)
      const scale = artifactChartScale(bars,block.range)
      return { kind:'chart',label:block.label,axis:scale.zero,bars:bars.map(({label,value})=>({
        label,value:formatReadingValue(value,block.unit),...artifactBarPosition(value,scale),
      })) }
    }
  }
}

export const artifactReadoutPixels = 640
export const readoutRowHeight = (row:ReadoutRow)=>row.kind==='field' ? 50 : row.kind==='text' ? row.label ? 84 : 60 : 44+row.bars.length*34

export function artifactReadout(artifact:WorldArtifact,read?:ReadWorldSignal) {
  if (!artifact.display) return
  const blocks = new Map(artifact.blocks.map(block=>[block.id,block]))
  const rows = artifact.display.blocks.map(id=>readoutRow(artifact,blocks.get(id)!,read))
  return { title:artifact.title,rows,pixels:90+rows.reduce((sum,row)=>sum+readoutRowHeight(row),0) }
}
export type ArtifactReadout = NonNullable<ReturnType<typeof artifactReadout>>

export type DisplayControl = {
  action:ArtifactDisplayAction;label:string;glyph:string;enabled:boolean
  x:number;y:number;width:number;height:number
}
export function readoutRows(frame:ArtifactReadout) {
  let top = 76
  return frame.rows.map(row=>{
    const height = readoutRowHeight(row)
    const entry = { row,top,height }
    top += height
    return entry
  })
}

export function fieldControls(row:Field,top:number):DisplayControl[] {
  const control = row.control
  if (!control) return []
  const placement = { y:top+5,height:35 }
  if (control.type==='toggle') return [{
    ...placement,x:447,width:155,enabled:true,action:{ id:control.id,kind:'toggle' },
    glyph:row.value,label:control.checked ? 'Uncheck '+row.label : 'Check '+row.label,
  }]
  const number = control.type==='number'
  return [{
    ...placement,x:359,width:43,enabled:!number||control.canDecrease,
    action:{ id:control.id,kind:number ? 'decrease' : 'previous' },
    glyph:number ? '−' : '‹',label:(number ? 'Decrease ' : 'Previous option for ')+row.label,
  },{
    ...placement,x:559,width:43,enabled:!number||control.canIncrease,
    action:{ id:control.id,kind:number ? 'increase' : 'next' },
    glyph:number ? '+' : '›',label:(number ? 'Increase ' : 'Next option for ')+row.label,
  }]
}

export function readoutControls(frame:ArtifactReadout) {
  return readoutRows(frame).flatMap(({row,top})=>row.kind==='field' ? fieldControls(row,top) : [])
}

export function readoutControlAt(frame:ArtifactReadout,u:number,v:number) {
  const x = u*artifactReadoutPixels, y = (1-v)*frame.pixels
  return readoutControls(frame).find(control=>control.enabled && x>=control.x && x<=control.x+control.width &&
    y>=control.y && y<=control.y+control.height)
}

export function artifactMount(artifact:WorldArtifact,readout:ArtifactReadout|undefined,designSize:readonly [number,number,number]) {
  const width = readout ? artifact.display?.width??artifactDisplayWidth : .9
  const height = readout ? width*readout.pixels/artifactReadoutPixels : .34
  const center = readout ? Math.max(designSize[1]*.54,height/2+.1) : designSize[1]*.54
  const at:NonNullable<WorldArtifactDisplay['at']> = artifact.display?.at??[0,center,designSize[2]/2+.018]
  return { width,height,at }
}
