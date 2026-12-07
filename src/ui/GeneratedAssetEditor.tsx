import { useCallback,useEffect,useMemo,useState } from 'react'
import { designFinishes,generatedObject } from '../shared/generated-design.js'
import type { GeneratedDesign,GeneratedJoint,GeneratedLight,GeneratedObject,GeneratedPart } from '../shared/generated-design.js'
import { roomObjectIssue } from '../shared/generated-room.js'
import { AssetPreview } from './LumaAssetPreview.js'
import { Modal } from './Modal.js'
import { GeneratedAssetPart,AssetNumber,AssetVector } from './GeneratedAssetPart.js'
import { changePartShape,fitAssetBounds,newGeneratedPart,partNames,removeGeneratedJoint } from './generated-asset-design.js'
import { makeGeneratedAssetFigure } from './generated-world-models.js'
import { downloadWorldObject } from './WorldArtifactSurface.js'
import { GeneratedRouteEditor } from './GeneratedRouteEditor.js'

const finishNames:Record<GeneratedDesign['finish'],string> = {
  jade:'Celadon',peach:'Apricot',glacier:'Glacier',iris:'Iris',
}
const draftPartTypes = Object.entries(partNames) as [GeneratedPart['shape'],string][]
const partName = (part:GeneratedPart)=>part.label || partNames[part.shape]

export function GeneratedAssetEditor({ object,title='Edit 3D object',action='Apply to layout',disabled,inRoom,apply,close }: {
  object:GeneratedObject; title?:string; action?:string; disabled?:boolean;inRoom?:boolean
  apply:(item:GeneratedObject)=>void; close:()=>void
}) {
  const [draft,setDraft] = useState(object.design)
  const [partIndex,setPartIndex] = useState(0)
  const [jointIndex,setJointIndex] = useState(0)
  const [tab,setTab] = useState<'parts'|'motion'|'lights'|'path'>('parts')
  const [route,setRoute] = useState(object.route)
  const [lightIndex,setLightIndex] = useState(0)
  const [newShape,setNewShape] = useState<GeneratedPart['shape']>('panel')
  const [lastValid,setLastValid] = useState(object.design)
  const part = draft.parts[partIndex]
  const joints = draft.joints??[]
  const joint = joints[jointIndex]
  const lights = draft.lights??[]
  const light = lights[lightIndex]
  const candidate = useMemo(()=>{
    const fitted = fitAssetBounds(draft.parts,draft.joints,draft.lights)
    const size = draft.size.map((value,index)=>Math.max(value,fitted[index])) as GeneratedDesign['size']
    const terrainAnchor = draft.parts.some(part=>part.shape==='terrain') ? undefined : object.terrainAnchor
    return generatedObject.safeParse({ ...object,terrainAnchor,route,design:{ ...draft,size } })
  },[draft,object,route])
  const geometry = candidate.success ? candidate.data.design : lastValid
  const placementError = candidate.success && inRoom ? roomObjectIssue(candidate.data) : undefined
  useEffect(()=>{ if (candidate.success) setLastValid(candidate.data.design) },[candidate])
  const loadFigure = useCallback(async()=>{
    const figure = makeGeneratedAssetFigure(geometry)
    await figure.ready
    return figure
  },[geometry])
  const localMotion = !!(object.motionInputs?.enabled || object.motionInputs?.rate)
  const motionLocked = joints.length===1 && (!!object.motionInputs?.travel || !route && localMotion)
  const lightingLocked = lights.length===1 && !!object.motionInputs?.light

  function selectPart(index:number) {
    if (!draft.parts[index]) return
    setPartIndex(index)
    setTab('parts')
  }
  function editPart(next:GeneratedPart) {
    setDraft(current=>({ ...current,parts:current.parts.map((item,index)=>index===partIndex ? next : item) }))
  }
  function addPart(next:GeneratedPart) {
    setDraft(current=>({ ...current,parts:[...current.parts,next] }))
    setPartIndex(draft.parts.length)
    setTab('parts')
  }
  function removePart() {
    const noSibling = part.joint!==undefined && !draft.parts.some((item,index)=>index!==partIndex && item.joint===part.joint)
    const next = { ...draft,parts:draft.parts.filter((_,index)=>index!==partIndex) }
    setDraft(noSibling ? removeGeneratedJoint(next,part.joint!) : next)
    setJointIndex(0)
    setPartIndex(Math.min(partIndex,next.parts.length-1))
  }
  function addJoint() {
    if (joints.length>=4 || part.shape==='water' || part.shape==='terrain' || part.joint!==undefined) return
    const next:GeneratedJoint = { motion:'turn',axis:'y',at:part.at,seconds:8,amount:1 }
    setDraft({ ...draft,joints:[...joints,next],parts:draft.parts.map((item,index)=>index===partIndex ? { ...item,joint:joints.length } : item) })
    setJointIndex(joints.length)
  }
  function editJoint(next:GeneratedJoint) {
    setDraft(current=>({ ...current,joints:current.joints?.map((item,index)=>index===jointIndex ? next : item) }))
  }
  function editLight(settings:Partial<GeneratedLight>) {
    setDraft(current=>({ ...current,lights:current.lights?.map((item,index)=>index===lightIndex ? { ...item,...settings } : item) }))
  }
  function addLight() {
    const next:GeneratedLight = { at:[0,draft.size[1]*.65,0],color:'#ffdfb3',intensity:22,range:5 }
    setDraft({ ...draft,lights:[...lights,next] })
    setLightIndex(lights.length)
  }
  const removePartBlocked = draft.parts.length===1 || (motionLocked && part.joint!==undefined &&
    !draft.parts.some((item,index)=>index!==partIndex && item.joint===part.joint))
  const dimensions = geometry.size.map(value=>Number(value.toFixed(3))).join(' × ')+' m'

  return <Modal title={title} wide close={close}>
    <form className="generated-asset-editor" noValidate onSubmit={event=>{
      event.preventDefault()
      if (candidate.success && !disabled && !placementError) apply(candidate.data)
    }}>
      <div className="asset-editor-grid">
        <section className="asset-editor-preview" aria-label="Object preview">
          <AssetPreview assetId={object.id} loadFigure={loadFigure} activePart={tab==='parts'||tab==='motion' ? partIndex : undefined}
            onSelectPart={selectPart} preserveView/>
          <small>{dimensions}</small>
        </section>
        <fieldset className="asset-editor-inspector" disabled={disabled}>
          <div className="asset-two-fields">
            <label>Object name<input value={draft.name} maxLength={70} onChange={event=>{
              const name = event.currentTarget.value
              setDraft(current=>({ ...current,name }))
            }}/></label>
            <label>Finish<select value={draft.finish} onChange={event=>{
              const finish = event.currentTarget.value as GeneratedDesign['finish']
              setDraft(current=>({ ...current,finish }))
            }}>{Object.entries(finishNames).map(([finish,name])=><option key={finish} value={finish}>{name}</option>)}</select></label>
          </div>
          <div className="asset-editor-actions" role="group" aria-label="Object editor">
            <button className="quiet" type="button" aria-pressed={tab==='parts'} onClick={()=>setTab('parts')}>Parts</button>
            <button className="quiet" type="button" aria-pressed={tab==='motion'} onClick={()=>setTab('motion')}>Motion</button>
            <button className="quiet" type="button" aria-pressed={tab==='path'} onClick={()=>setTab('path')}>Path</button>
            <button className="quiet" type="button" aria-pressed={tab==='lights'} onClick={()=>setTab('lights')}>Lights</button>
            <button className="quiet" type="button" onClick={()=>setDraft(current=>({ ...current,size:fitAssetBounds(current.parts,current.joints,current.lights) }))}>Fit bounds to parts</button>
          </div>
          {tab==='parts' ? <>
            <label>Selected part<select value={partIndex} onChange={event=>selectPart(Number(event.currentTarget.value))}>
              {draft.parts.map((item,index)=><option key={index} value={index}>{index+1}. {partName(item)}</option>)}
            </select></label>
            <GeneratedAssetPart key={partIndex} part={part} finish={draft.finish} joints={joints.length} onChange={editPart}/>
            <div className="asset-add-part">
              <label>Add shape<select value={newShape} onChange={event=>setNewShape(event.currentTarget.value as GeneratedPart['shape'])}>
                {draftPartTypes.map(([shape,label])=><option key={shape} value={shape}>{label}</option>)}
              </select></label>
              <button type="button" className="quiet" disabled={draft.parts.length>=64} onClick={()=>addPart(changePartShape(newGeneratedPart(),newShape))}>Add part</button>
            </div>
            <div className="asset-editor-actions">
              <button type="button" className="quiet" disabled={draft.parts.length>=64} onClick={()=>addPart(part)}>Duplicate part</button>
              <button type="button" className="quiet" disabled={removePartBlocked} onClick={removePart}>Remove part</button>
            </div>
          </> : tab==='motion' ? <>
            <div className="asset-add-part">
              <label>Part to animate<select value={partIndex} onChange={event=>setPartIndex(Number(event.currentTarget.value))}>
                {draft.parts.map((item,index)=><option key={index} value={index}>{index+1}. {partName(item)}</option>)}
              </select></label>
              <button type="button" className="quiet" disabled={part.shape==='water' || part.shape==='terrain' || part.joint!==undefined || joints.length>=4} onClick={addJoint}>Add joint</button>
            </div>
            {joint && <fieldset className="asset-joint">
              <legend>Joint settings</legend>
              <label>Selected joint<select value={jointIndex} onChange={event=>setJointIndex(Number(event.currentTarget.value))}>
                {joints.map((item,index)=><option key={index} value={index}>Joint {index+1} · {item.motion}</option>)}
              </select></label>
              <div className="asset-two-fields">
                <label>Motion type<select value={joint.motion} onChange={event=>{
                  const motion = event.currentTarget.value as GeneratedJoint['motion']
                  const { direction,...settings } = joint
                  editJoint(motion==='slide' ? { ...settings,motion,direction } :
                    { ...settings,motion,amount:Math.min(1.6,joint.amount),seconds:motion==='turn' ? joint.seconds : Math.max(2,joint.seconds) })
                }}>
                  <option value="turn">Turn</option><option value="swing">Swing</option><option value="glide">Glide</option>
                  <option value="slide">Slide to position</option>
                </select></label>
                <label>Axis<select value={joint.axis} onChange={event=>editJoint({ ...joint,axis:event.currentTarget.value as GeneratedJoint['axis'] })}>
                  <option value="x">X</option><option value="y">Y</option><option value="z">Z</option>
                </select></label>
              </div>
              <div className="asset-two-fields">
                <AssetNumber label={joint.motion==='slide' ? 'Seconds for full travel' : 'Seconds per cycle'} value={joint.seconds}
                  min={joint.motion==='slide' || joint.motion==='turn' ? .25 : 2} max={30} step={.05} onValue={seconds=>editJoint({ ...joint,seconds })}/>
                {joint.motion!=='turn' && <AssetNumber label={joint.motion==='swing' ? 'Swing (radians)' : 'Travel (meters)'} value={joint.amount}
                  min={.05} max={joint.motion==='slide' ? 4 : 1.6} onValue={amount=>editJoint({ ...joint,amount })}/>}
              </div>
              {joint.motion==='slide' && <label>Slide direction<select value={joint.direction??1}
                onChange={event=>editJoint({ ...joint,direction:event.currentTarget.value==='-1' ? -1 : 1 })}>
                <option value={1}>Positive</option><option value={-1}>Negative</option>
              </select></label>}
              {(joint.motion==='turn'||joint.motion==='swing') && <fieldset><legend>Pivot in meters</legend>
                <AssetVector labels={['Pivot X','Pivot Y','Pivot Z']} values={joint.at} min={-12} max={12} onValue={at=>editJoint({ ...joint,at })}/>
              </fieldset>}
              <button type="button" className="quiet" disabled={motionLocked} onClick={()=>{
                setDraft(current=>removeGeneratedJoint(current,jointIndex))
                setJointIndex(Math.max(0,jointIndex-1))
              }}>Remove joint</button>
              {motionLocked && <small>Clear the artifact’s motion controls before removing its last joint.</small>}
            </fieldset>}
          </> : tab==='path' ? <GeneratedRouteEditor route={route}
            available={!draft.parts.some(part=>part.shape==='water' || part.shape==='terrain')}
            locked={localMotion && !joints.length} onChange={setRoute}/> : <>
            <div className="asset-editor-actions">
              {!!lights.length && <label>Selected light<select value={lightIndex} onChange={event=>setLightIndex(Number(event.currentTarget.value))}>
                {lights.map((_,index)=><option key={index} value={index}>Light {index+1}</option>)}
              </select></label>}
              <button type="button" className="quiet" disabled={lights.length>=4} onClick={addLight}>Add light</button>
            </div>
            {light && <fieldset className="asset-joint">
              <legend>Point light</legend>
              <div className="asset-two-fields">
                <label>Color<input type="color" value={light.color} onChange={event=>editLight({ color:event.currentTarget.value })}/></label>
                <label>When lit<select value={light.mode??'always'} onChange={event=>editLight({
                  mode:event.currentTarget.value==='dusk' ? 'dusk' : 'always',
                })}><option value="always">Any time</option><option value="dusk">At dusk</option></select></label>
                <AssetNumber label="Intensity (cd)" value={light.intensity} min={.1} max={60} step={.1} onValue={intensity=>editLight({ intensity })}/>
                <AssetNumber label="Range (m)" value={light.range} min={.5} max={14} step={.1} onValue={range=>editLight({ range })}/>
              </div>
              <fieldset><legend>Position in meters</legend>
                <AssetVector labels={['Light X','Light Y','Light Z']} values={light.at} min={-12} max={12} onValue={at=>editLight({ at })}/>
              </fieldset>
              {!!joints.length && <label>Follow joint<select value={light.joint??''} onChange={event=>editLight({
                joint:event.currentTarget.value==='' ? undefined : Number(event.currentTarget.value),
              })}>
                <option value="">Fixed to object</option>
                {joints.map((item,index)=><option key={index} value={index}>Joint {index+1} · {item.motion}</option>)}
              </select></label>}
              <button type="button" className="quiet" disabled={lightingLocked} onClick={()=>{
                const next = lights.filter((_,index)=>index!==lightIndex)
                setDraft({ ...draft,lights:next.length ? next : undefined })
                setLightIndex(Math.max(0,lightIndex-1))
              }}>Remove light</button>
              {lightingLocked && <small>Clear the artifact’s brightness control before removing its last light.</small>}
            </fieldset>}
          </>}
        </fieldset>
      </div>
      {!candidate.success && <p className="asset-editor-error error" role="alert">
        {draft.name.trim() ? candidate.error.issues[0]?.message : 'Enter an object name.'}
      </p>}
      {placementError && <p className="asset-editor-error error" role="alert">{placementError}</p>}
      <footer className="modal-footer">
        <button type="button" className="quiet" disabled={!candidate.success} onClick={()=>{
          if (candidate.success) downloadWorldObject(candidate.data)
        }}>Download 3D object</button>
        <button type="button" className="quiet" onClick={close}>Cancel</button>
        <button type="submit" className="primary" disabled={disabled||!candidate.success||!!placementError}>{action}</button>
      </footer>
    </form>
  </Modal>
}
