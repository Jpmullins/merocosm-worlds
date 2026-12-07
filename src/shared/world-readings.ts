import { z } from 'zod'
import { identifier } from './identifier.js'

const siteMetrics = ['moving-routes','routed-objects'] as const
const objectMetrics = ['route-progress','route-height','slide-position','lamp-brightness'] as const
const objectFields = { metric:z.enum(objectMetrics),joint:z.int().min(0).max(3).optional() }
export const worldReadingSource = z.discriminatedUnion('scope',[
  z.strictObject({ scope:z.literal('site'),metric:z.enum(siteMetrics) }),
  z.strictObject({ scope:z.literal('self'),...objectFields }),
  z.strictObject({ scope:z.literal('object'),floor:z.int().min(0).max(100),objectId:identifier,...objectFields }),
]).refine(source=>!('joint' in source) || source.joint===undefined || source.metric==='slide-position',
  'A joint index applies to a slide position reading.')

export type WorldReadingSource = z.infer<typeof worldReadingSource>
export type ReadingObject = { floor:number;objectId:string }
export type WorldReadings = ReadonlyMap<string,number>
export type ReadWorldSignal = (source:WorldReadingSource)=>number|undefined
export const emptyWorldReadings:WorldReadings = new Map()

export const readingMetrics = {
  'moving-routes':{label:'Moving objects',unit:undefined},
  'routed-objects':{label:'Objects with paths',unit:undefined},
  'route-progress':{label:'Route progress',unit:'%'},
  'route-height':{label:'Height above floor',unit:'m'},
  'slide-position':{label:'Slide position',unit:'%'},
  'lamp-brightness':{label:'Lamp brightness',unit:'%'},
} satisfies Record<WorldReadingSource['metric'],{label:string;unit:string|undefined}>

export const siteReadingKey = (metric:typeof siteMetrics[number])=>'site/'+metric
export const objectReadingKey = (floor:number,id:string,metric:typeof objectMetrics[number],joint?:number)=>
  `${floor}/${id}/${metric}${joint===undefined ? '' : '/'+joint}`

export function readingValue(snapshot:WorldReadings,source:WorldReadingSource,owner?:ReadingObject) {
  if (source.scope==='site') return snapshot.get(siteReadingKey(source.metric))
  const target = source.scope==='self' ? owner : source
  return target && snapshot.get(objectReadingKey(target.floor,target.objectId,source.metric,source.joint))
}

const formatter = new Intl.NumberFormat(undefined,{maximumFractionDigits:4})
export function formatReadingValue(value:number|null|undefined,unit?:string) {
  return value==null ? '—' : formatter.format(value)+(unit ? ' '+unit : '')
}

export const artifactReadingGuide = 'Use read-only live artifact blocks {type:"reading",id,label,source}. Source {scope:"site",metric:"moving-routes"|"routed-objects"} gives the current scene count. Source {scope:"object",floor,objectId,metric,joint?} reads a generated object in this place. Scope "self" omits floor and objectId. Metrics "route-progress" (percent) and "route-height" (meters above its floor) require a path, "slide-position" (percent) requires a slide and accepts its optional zero-based joint, and "lamp-brightness" (percent) requires authored lights. Reference numeric inputs or reading block IDs from a chart with bars [{label,input}]. Use chart range:{min:0,max:100} for comparable percent bars. Include reading or chart block IDs in artifact.display to show them on the object. Live values come from the scene and are read-only.'
