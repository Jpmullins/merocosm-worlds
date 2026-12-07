import { z } from 'zod'
import { identifier } from './identifier.js'
import type { GeneratedObject } from './generated-design.js'
import type { SiteLayout } from './society.js'
import type { WorldArtifactBlock } from './world-artifact.js'
import { unitArtifactInput } from './world-artifact.js'

const motionObject = z.strictObject({ floor:z.int().min(0).max(100),objectId:identifier })
const motionTarget = motionObject.extend({ channel:z.enum(['enabled','rate','travel','light']) })
export const worldMotionLink = z.strictObject({ source:motionObject,inputId:identifier,target:motionTarget })
export const worldMotionLinks = z.array(worldMotionLink).max(192)
export const worldMotionConnections = z.array(worldMotionLink.omit({ source:true })).max(192)
export type WorldMotionLink = z.infer<typeof worldMotionLink>
export type MotionObject = z.infer<typeof motionObject>
export type MotionChannel = WorldMotionLink['target']['channel']
export type MotionValues = { enabled?:boolean;rate?:number;travel?:number;light?:number }

export const motionObjectKey = (floor:number,objectId:string)=>floor+'/'+objectId
export const motionTargetKey = ({floor,objectId,channel}:WorldMotionLink['target'])=>motionObjectKey(floor,objectId)+'/'+channel
export function motionInputChannels(block:WorldArtifactBlock|undefined):MotionChannel[] {
  const channels:MotionChannel[] = []
  if (block?.type==='check') channels.push('enabled')
  if (block?.type==='number' && block.min>0 && block.max<=4) channels.push('rate')
  if (unitArtifactInput(block)!==undefined) channels.push('travel','light')
  return channels
}

export function supportsWorldChannel(item:GeneratedObject|undefined,channel:MotionChannel) {
  if (channel==='light') return !!item?.design.lights?.length
  if (channel==='travel') return !!item?.design.joints?.some(joint=>joint.motion==='slide')
  return !!(item?.route || item?.design.joints?.length)
}

function objectIndex(sites:readonly SiteLayout[]) {
  const objects = new Map<string,GeneratedObject>()
  for (const {floor,generated} of sites) for (const item of generated??[]) objects.set(motionObjectKey(floor,item.id),item)
  return objects
}

export function motionLinkIssues(sites:readonly SiteLayout[],links:readonly WorldMotionLink[]) {
  if (!links.length) return []
  const objects = objectIndex(sites), targets = new Set<string>()
  return links.flatMap(({source,inputId,target},index)=>{
    const from = motionObjectKey(source.floor,source.objectId), to = motionObjectKey(target.floor,target.objectId)
    const destination = objects.get(to)
    const sourceBlock = objects.get(from)?.artifact?.blocks.find(block=>block.id===inputId)
    const socket = motionTargetKey(target)
    let message = ''
    if (from===to) message = 'Use the artifact editor to control its own object.'
    else if (!motionInputChannels(sourceBlock).includes(target.channel)) {
      message = target.channel==='enabled' ? 'Link the run state to an existing artifact checkbox.' :
        target.channel==='rate' ? 'Link the speed to an existing numeric input with a positive range through 4×.' :
          'Link position or brightness to a checkbox or a numeric input ranging from 0 to 1.'
    } else if (!supportsWorldChannel(destination,target.channel)) {
      message = target.channel==='travel' ? 'Choose an object with a slide joint for the position link.' :
        target.channel==='light' ? 'Choose an object with an authored light for the brightness link.' :
          'Choose an existing animated object for the motion link.'
    } else if (destination?.motionInputs?.[target.channel]) message = 'This setting is already driven by the object’s own artifact.'
    else if (targets.has(socket)) message = 'Each object setting can have one linked input.'
    targets.add(socket)
    return message ? [{ index,message }] : []
  })
}

export function linkedWorldMotion(sites:readonly SiteLayout[],links:readonly WorldMotionLink[]):ReadonlyMap<string,MotionValues> {
  const values = new Map<string,MotionValues>()
  if (!links.length) return values
  const objects = objectIndex(sites)
  for (const {source,inputId,target} of links) {
    const block = objects.get(motionObjectKey(source.floor,source.objectId))?.artifact?.blocks.find(block=>block.id===inputId)
    const key = motionObjectKey(target.floor,target.objectId)
    const current = values.get(key)
    if (target.channel==='enabled' && block?.type==='check') values.set(key,{ ...current,enabled:block.done })
    if (target.channel==='rate' && block?.type==='number' && motionInputChannels(block).includes('rate')) {
      values.set(key,{ ...current,rate:block.value })
    }
    if (target.channel==='travel' || target.channel==='light') {
      const value = unitArtifactInput(block)
      if (value!==undefined) values.set(key,{ ...current,[target.channel]:value })
    }
  }
  return values
}
