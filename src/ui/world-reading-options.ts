import type { GeneratedObject } from '../shared/generated-design.js'
import type { SiteLayout } from '../shared/society.js'
import { readingMetrics } from '../shared/world-readings.js'
import type { ReadingObject,WorldReadingSource } from '../shared/world-readings.js'

type ReadingOption = { source:WorldReadingSource;label:string }
export type ReadingGroup = { label:string;options:ReadingOption[] }

export function readingSourceKey(source:WorldReadingSource) {
  return [source.scope,source.metric,'floor' in source ? source.floor : '',
    'objectId' in source ? source.objectId : '','joint' in source ? source.joint : ''].join('/')
}

export function readingChoices(sites:readonly SiteLayout[],owner?:ReadingObject) {
  const groups:ReadingGroup[] = [{ label:'Scene',options:[
    { source:{scope:'site',metric:'moving-routes'},label:readingMetrics['moving-routes'].label },
    { source:{scope:'site',metric:'routed-objects'},label:readingMetrics['routed-objects'].label },
  ] }]
  function objectOptions(item:GeneratedObject,floor:number,isSelf:boolean) {
    const options:ReadingOption[] = []
    function add(metric:'route-progress'|'route-height'|'slide-position'|'lamp-brightness',joint?:number,label=readingMetrics[metric].label) {
      const source:WorldReadingSource = isSelf ? {scope:'self',metric,joint} : {scope:'object',floor,objectId:item.id,metric,joint}
      options.push({ source,label })
    }
    if (item.route) {
      add('route-progress')
      add('route-height')
    }
    if (item.design.lights?.length) add('lamp-brightness')
    item.design.joints?.forEach((joint,index)=>{
      if (joint.motion==='slide') add('slide-position',index,`Slide ${index+1} position`)
    })
    return options
  }
  const own = sites.find(site=>site.floor===owner?.floor)?.generated?.find(item=>item.id===owner?.objectId)
  if (own && owner) {
    const options = objectOptions(own,owner.floor,true)
    if (options.length) groups.push({ label:'This object',options })
  }
  const objects = sites.flatMap(({floor,generated})=>(generated??[]).map(item=>({floor,item})))
  for (const { floor,item } of objects) {
    if (floor===owner?.floor && item.id===owner?.objectId) continue
    const options = objectOptions(item,floor,false)
    if (!options.length) continue
    const identical = objects.filter(entry=>entry.floor===floor && entry.item.design.name===item.design.name).length>1
    const placement = identical ? ' · '+item.id : ''
    groups.push({ label:`${item.design.name}${placement} · Floor ${floor+1}`,options })
  }
  return groups
}
