import { z } from 'zod'
import { identifier } from './identifier.js'
import { worldReadingSource } from './world-readings.js'
import type { ReadWorldSignal } from './world-readings.js'

const shortLabel = z.string().trim().min(1).max(80)
const fieldLabel = z.string().trim().min(1).max(160)
const number = z.number().min(-1_000_000).max(1_000_000)
const option = z.strictObject({ id:identifier,label:shortLabel })
const series = z.union([
  z.strictObject({ label:shortLabel,value:number }),
  z.strictObject({ label:shortLabel,input:identifier }),
])
const chartRange = z.strictObject({ min:number.max(0),max:number.min(0) })
  .refine(({min,max})=>min<max,'Give the chart a range including zero with distinct endpoints.')
const artifactBlock = z.discriminatedUnion('type', [
  z.strictObject({ type:z.literal('text'),id:identifier,text:z.string().trim().min(1).max(2000) }),
  z.strictObject({ type:z.literal('metric'),id:identifier,label:shortLabel,value:z.string().trim().min(1).max(90) }),
  z.strictObject({ type:z.literal('reading'),id:identifier,label:shortLabel,source:worldReadingSource }),
  z.strictObject({ type:z.literal('check'),id:identifier,label:fieldLabel,done:z.boolean() }),
  z.strictObject({ type:z.literal('number'),id:identifier,label:fieldLabel,value:number,min:number,max:number,
    step:z.number().positive().max(1000).optional(),unit:z.string().trim().min(1).max(12).optional() }),
  z.strictObject({ type:z.literal('choice'),id:identifier,label:fieldLabel,value:identifier,options:z.array(option).min(2).max(12) }),
  z.strictObject({ type:z.literal('notes'),id:identifier,label:fieldLabel,value:z.string().max(2000) }),
  z.strictObject({ type:z.literal('chart'),id:identifier,label:fieldLabel,unit:z.string().trim().min(1).max(12).optional(),
    bars:z.array(series).min(1).max(8),range:chartRange.optional() }),
])
const section = z.strictObject({ title:shortLabel.optional(),columns:z.union([z.literal(1),z.literal(2)]).optional(),
  blocks:z.array(identifier).min(1).max(24) })
export const artifactDisplayBlockLimit = 4
export const artifactDisplayWidth = 1.45
export const artifactDisplayMountBounds = [[-12,12],[.2,24],[-12.5,12.5]] as const
const display = z.strictObject({
  blocks:z.array(identifier).min(1).max(artifactDisplayBlockLimit),
  width:z.number().min(.5).max(3).optional(),
  at:z.tuple([
    z.number().min(artifactDisplayMountBounds[0][0]).max(artifactDisplayMountBounds[0][1]),
    z.number().min(artifactDisplayMountBounds[1][0]).max(artifactDisplayMountBounds[1][1]),
    z.number().min(artifactDisplayMountBounds[2][0]).max(artifactDisplayMountBounds[2][1]),
  ]).optional(),
})
export const worldArtifact = z.strictObject({
  title:z.string().trim().min(1).max(100),blocks:z.array(artifactBlock).min(1).max(24),
  sections:z.array(section).min(1).max(8).optional(),
  display:display.optional(),
}).superRefine((artifact,ctx)=>{
  const blocks = new Map(artifact.blocks.map(block=>[block.id,block]))
  const issue = (message:string,path:(string|number)[])=>ctx.addIssue({code:'custom',message,path})
  if (blocks.size!==artifact.blocks.length) issue('Each artifact block needs a unique ID.',['blocks'])
  if (artifact.sections) {
    const slots = artifact.sections.flatMap(section=>section.blocks)
    if (slots.length!==blocks.size || new Set(slots).size!==slots.length || slots.some(id=>!blocks.has(id))) {
      issue('Place every artifact block in exactly one section.',['sections'])
    }
  }
  if (artifact.display) {
    const shown = artifact.display.blocks
    if (new Set(shown).size!==shown.length || shown.some(id=>!blocks.has(id))) {
      issue('Choose distinct existing blocks for the world display.',['display','blocks'])
    }
    if (shown.filter(id=>blocks.get(id)?.type==='chart').length>1) {
      issue('A world display can show one chart at a time.',['display','blocks'])
    }
  }
  for (const [index,block] of artifact.blocks.entries()) {
    const path = ['blocks',index]
    if (block.type==='number' && (block.min>=block.max || block.value<block.min || block.value>block.max)) {
      issue('The value must fit within the numeric field’s range.',path)
    }
    if (block.type==='choice') {
      const ids = new Set(block.options.map(option=>option.id))
      if (ids.size!==block.options.length || !ids.has(block.value)) issue('Choose one of the field’s unique options.',path)
    }
    if (block.type==='chart' && block.bars.some(bar=>{
      if (!('input' in bar)) return false
      const source = blocks.get(bar.input)
      return source?.type!=='number' && source?.type!=='reading'
    })) {
      issue('A chart can reference numeric inputs or live readings on its artifact.',path)
    }
  }
})

export type WorldArtifact = z.infer<typeof worldArtifact>
export type WorldArtifactBlock = z.infer<typeof artifactBlock>
export function unitArtifactInput(block:WorldArtifactBlock|undefined) {
  if (block?.type==='check') return block.done ? 1 : 0
  if (block?.type==='number' && block.min>=0 && block.max<=1) return block.value
}
export type WorldArtifactDisplay = z.infer<typeof display>
export const artifactDisplayAction = z.strictObject({
  id:identifier,kind:z.enum(['toggle','decrease','increase','previous','next']),
})
export type ArtifactDisplayAction = z.infer<typeof artifactDisplayAction>
export const artifactDisplayGuide = 'For a live readout on the object itself set artifact.display:{blocks:[existing block IDs],width?:number,at?:[x,y,z]}. Choose up to four blocks in display order with at most one chart. Width is .5 to 3 meters, default 1.45. The optional position is in local meters with positive Y measured from the object base and the screen facing local positive Z. Omit at to mount it on the front. Displayed checkboxes, numbers and choices provide direct controls in walk mode and save changes to the artifact; a number uses its authored step when supplied.'
export const artifactInputChanges = z.array(z.strictObject({
  id:identifier,value:z.union([z.boolean(),number,z.string().max(2000)]),
})).min(1).max(24).refine(changes=>new Set(changes.map(change=>change.id)).size===changes.length,
  'Supply each artifact field once.')
export type ArtifactInputChanges = z.infer<typeof artifactInputChanges>

export function applyArtifactInputs(artifact:WorldArtifact, input:ArtifactInputChanges):WorldArtifact {
  const changes = new Map(artifactInputChanges.parse(input).map(change=>[change.id,change.value]))
  const blocks = artifact.blocks.map(block=>{
    if (!changes.has(block.id)) return block
    const value = changes.get(block.id)
    changes.delete(block.id)
    if (block.type==='check' && typeof value==='boolean') return { ...block,done:value }
    if (block.type==='number' && typeof value==='number') return { ...block,value }
    if ((block.type==='choice'||block.type==='notes') && typeof value==='string') return { ...block,value }
    throw new Error('Choose a saved input and supply a value in its format.')
  })
  if (changes.size) throw new Error('One of the artifact inputs could not be found.')
  return worldArtifact.parse({ ...artifact,blocks })
}

export function applyArtifactDisplayAction(artifact:WorldArtifact,input:ArtifactDisplayAction) {
  const { id,kind } = artifactDisplayAction.parse(input)
  const block = artifact.display?.blocks.includes(id) && artifact.blocks.find(item=>item.id===id)
  if (!block) throw new Error('Choose a control on the world display.')
  if (block.type==='check' && kind==='toggle') return applyArtifactInputs(artifact,[{ id,value:!block.done }])
  if (block.type==='number' && (kind==='decrease'||kind==='increase')) {
    if ((kind==='decrease' && block.value<=block.min) || (kind==='increase' && block.value>=block.max)) return artifact
    const step = block.step??Math.min(1,(block.max-block.min)/20)
    const next = Number((block.value+(kind==='increase' ? step : -step)).toPrecision(15))
    const value = Math.max(block.min,Math.min(block.max,next))
    if ((kind==='increase' && value<=block.value) || (kind==='decrease' && value>=block.value)) return artifact
    return applyArtifactInputs(artifact,[{ id,value }])
  }
  if (block.type==='choice' && (kind==='previous'||kind==='next')) {
    const index = block.options.findIndex(option=>option.id===block.value)
    const direction = kind==='next' ? 1 : -1
    const value = block.options[(index+direction+block.options.length)%block.options.length].id
    return applyArtifactInputs(artifact,[{ id,value }])
  }
  throw new Error('This displayed field does not support that action.')
}

export function artifactUsesReadings(artifact:WorldArtifact,shown?:readonly string[]) {
  const readings = new Set(artifact.blocks.filter(block=>block.type==='reading').map(block=>block.id))
  if (!shown || !readings.size) return readings.size>0
  return artifact.blocks.some(block=>shown.includes(block.id) && (block.type==='reading' ||
    block.type==='chart' && block.bars.some(bar=>'input' in bar && readings.has(bar.input))))
}

export function chartValues(artifact:WorldArtifact,chart:Extract<WorldArtifactBlock,{type:'chart'}>,read?:ReadWorldSignal) {
  const blocks = new Map(artifact.blocks.map(block=>[block.id,block]))
  return chart.bars.map(bar=>{
    if ('value' in bar) return { label:bar.label,value:bar.value }
    const source = blocks.get(bar.input)
    const value = source?.type==='number' ? source.value : source?.type==='reading' ? read?.(source.source) : undefined
    return { label:bar.label,value:value??null }
  })
}

export function artifactChartScale(bars:readonly { value:number|null }[],range?:{min:number;max:number}) {
  const values = bars.flatMap(bar=>bar.value===null ? [] : [bar.value])
  const min = range?.min??Math.min(0,...values)
  const max = range?.max??Math.max(0,...values)
  const domain = max-min || 1
  return { min,max,domain,zero:min===0 ? 0 : -min/domain }
}

export function artifactBarPosition(value:number|null,{min,max,domain}:ReturnType<typeof artifactChartScale>) {
  const bounded = Math.min(max,Math.max(min,value??0))
  return { start:(Math.min(0,bounded)-min)/domain,length:Math.abs(bounded)/domain }
}
