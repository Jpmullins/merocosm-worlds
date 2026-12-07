import { useState } from 'react'
import type { SiteLayout } from '../shared/society.js'
import type { WorldArtifact } from '../shared/world-artifact.js'
import { motionInputChannels,motionLinkIssues,motionObjectKey,motionTargetKey,supportsWorldChannel } from '../shared/world-motion.js'
import type { MotionChannel,MotionObject,WorldMotionLink } from '../shared/world-motion.js'
import { Modal } from './Modal.js'

export type MotionConnection = Omit<WorldMotionLink,'source'>
const motionLabels = { enabled:'Run state',rate:'Speed',travel:'Slide position',light:'Lamp brightness' }

export function WorldMotionEditor({ artifact,source,sites,links,initial,save,close }:{
  artifact:WorldArtifact;source:MotionObject;sites:readonly SiteLayout[];links:readonly WorldMotionLink[];initial:MotionConnection[]
  save:(connections:MotionConnection[])=>Promise<boolean>;close:()=>void
}) {
  const availableInputs = artifact.blocks.filter(block=>motionInputChannels(block).length)
  const [connections,setConnections] = useState(initial)
  const [inputId,setInputId] = useState(availableInputs[0]?.id??'')
  const [objectKey,setObjectKey] = useState('')
  const [selectedChannel,setSelectedChannel] = useState<MotionChannel>()
  const [saving,setSaving] = useState(false)
  const [error,setError] = useState('')
  const sourceKey = motionObjectKey(source.floor,source.objectId)
  const otherLinks = links.filter(link=>motionObjectKey(link.source.floor,link.source.objectId)!==sourceKey)
  const channels = motionInputChannels(availableInputs.find(block=>block.id===inputId))
  const channel = selectedChannel && channels.includes(selectedChannel) ? selectedChannel : channels[0]
  const occupied = new Set([...otherLinks,...connections].map(link=>motionTargetKey(link.target)))
  const targets = sites.flatMap(({floor,generated})=>(generated??[])
    .filter(item=>(item.route || item.design.joints?.length || item.design.lights?.length) && motionObjectKey(floor,item.id)!==sourceKey)
    .map(item=>({ floor,objectId:item.id,item,key:motionObjectKey(floor,item.id) })))
  const eligible = channel ? targets.filter(({floor,objectId,item})=>!item.motionInputs?.[channel] &&
    supportsWorldChannel(item,channel) &&
    !occupied.has(motionTargetKey({ floor,objectId,channel }))) : []
  const chosen = eligible.find(target=>target.key===objectKey)
  const changed = JSON.stringify(initial)!==JSON.stringify(connections)
  function objectLabel({floor,item}:typeof targets[number]) {
    return targets.filter(target=>target.floor===floor && target.item.design.name===item.design.name).length>1 ?
      `${item.design.name} (${item.x.toFixed(1)}, ${item.z.toFixed(1)})` : item.design.name
  }

  async function submit() {
    if (!changed || saving) return
    const issues = motionLinkIssues(sites,[...otherLinks,...connections.map(link=>({ ...link,source }))])
    if (issues.length) { setError(issues[0].message);return }
    setSaving(true)
    setError('')
    try {
      if (await save(connections)) close()
      else setError('The world links could not be saved.')
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'The world links could not be saved.')
    } finally { setSaving(false) }
  }

  return <Modal title="World links" close={()=>{ if (!saving) close() }}>
    <form className="world-motion-editor" onSubmit={event=>{ event.preventDefault();void submit() }}>
      <h3>{artifact.title}</h3>
      {connections.length>0 && <ul aria-label="World connections">{connections.map(({ inputId,target })=>{
        const input = availableInputs.find(block=>block.id===inputId)
        const object = targets.find(item=>item.key===motionObjectKey(target.floor,target.objectId))
        const label = object ? objectLabel(object) : target.objectId
        const key = motionTargetKey(target)
        return <li key={key}>
          <div><strong>{label}</strong><small>{motionLabels[target.channel]} · Floor {target.floor+1}
            {input && 'label' in input ? ' · '+input.label : ''}</small></div>
          <button type="button" className="quiet" disabled={saving} aria-label={`Remove ${motionLabels[target.channel].toLowerCase()} link for ${label}`}
            onClick={()=>{ setConnections(current=>current.filter(link=>motionTargetKey(link.target)!==key));setError('') }}>Remove</button>
        </li>
      })}</ul>}
      <fieldset disabled={saving || !availableInputs.length}>
        <legend>Add a connection</legend>
        <label>Artifact input<select value={inputId} onChange={event=>{ setInputId(event.currentTarget.value);setObjectKey('');setSelectedChannel(undefined) }}>
          {availableInputs.map(block=>'label' in block && <option key={block.id} value={block.id}>{block.label}</option>)}
        </select></label>
        {channels.length>1 && <label>Object setting<select name="channel" value={channel??''} onChange={event=>{
          setSelectedChannel(event.currentTarget.value as MotionChannel)
          setObjectKey('')
        }}>
          {channels.map(setting=><option key={setting} value={setting}>{motionLabels[setting]}</option>)}
        </select></label>}
        <label>Target object<select name="targetObject" value={chosen?.key??''} disabled={!eligible.length} onChange={event=>setObjectKey(event.currentTarget.value)}>
          <option value="">{eligible.length ? 'Choose an object' : 'No eligible objects'}</option>
          {eligible.map(target=><option key={target.key} value={target.key}>{objectLabel(target)} · Floor {target.floor+1}</option>)}
        </select></label>
        <button type="button" className="quiet" disabled={!chosen || !channel} onClick={()=>{
          if (!chosen || !channel) return
          setConnections(current=>[...current,{ inputId,target:{ floor:chosen.floor,objectId:chosen.objectId,channel } }])
          setObjectKey('')
          setError('')
        }}>Add link</button>
      </fieldset>
      {error && <p className="error" role="alert">{error}</p>}
      <footer className="modal-footer">
        <button type="button" className="quiet" disabled={saving} onClick={close}>Cancel</button>
        <button type="submit" className="primary" disabled={saving || !changed}>{saving ? 'Saving…' : 'Save links'}</button>
      </footer>
    </form>
  </Modal>
}
