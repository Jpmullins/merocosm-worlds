import { defaultWaterFlow,generatedDesignPart,generatedMaterials,generatedPartTexture,generatedShapes,generatedTextureStyles,terrainMaterials } from '../shared/generated-design.js'
import type { GeneratedDesign,GeneratedPart,GeneratedTerrain } from '../shared/generated-design.js'
import { changePartShape,partNames } from './generated-asset-design.js'
import { generatedPartColor } from './generated-world-models.js'
import { AssetProfilePlot } from './AssetProfilePlot.js'
import { blendSweepPoint,sampleSweep,sweepPointLimit,sweepRadiusMin } from '../shared/generated-sweep.js'
import type { SweepPoint } from '../shared/generated-sweep.js'
import { resizeTerrainGrid,terrainGridLimit } from '../shared/generated-terrain.js'
import { useState } from 'react'

export function AssetNumber({ label,value,onValue,min,max,step=.01 }: {
  label:string; value:number; onValue:(value:number)=>void; min?:number; max?:number; step?:number
}) {
  return <label>{label}<input type="number" value={Number.isFinite(value) ? value : ''} min={min} max={max} step={step}
    onChange={event=>onValue(event.currentTarget.valueAsNumber)}/></label>
}

export function AssetVector({ labels,values,onValue,min,max }: {
  labels:readonly [string,string,string]; values:[number,number,number]; onValue:(value:[number,number,number])=>void; min?:number; max?:number
}) {
  return <div className="asset-vector">{labels.map((label,index)=>
    <AssetNumber key={label} label={label} value={values[index]} min={min} max={max} onValue={value=>{
      const next:[number,number,number] = [...values]
      next[index] = value
      onValue(next)
    }}/>)}</div>
}

type ProfilePart = Extract<GeneratedPart,{shape:'lathe'|'extrusion'|'water'}>
type Point = [number,number]
function replacePoints(part:ProfilePart,points:Point[]):ProfilePart {
  return part.shape==='lathe' ? { ...part,profile:points } : { ...part,outline:points }
}

function nextPoint(part:ProfilePart) {
  const lathe = part.shape==='lathe'
  const points = lathe ? part.profile : part.outline
  const edges = points.slice(0,lathe ? -1 : points.length).map(([x,y],index)=>{
    const [x2,y2] = points[(index+1)%points.length]
    return { index,dx:x2-x,dy:y2-y,x:(x+x2)/2,y:(y+y2)/2,length:Math.hypot(x2-x,y2-y) }
  })
  for (const edge of edges.sort((a,b)=>lathe ? b.dy-a.dy : b.length-a.length)) {
    const candidates:Point[] = lathe ? [[edge.x,edge.y]] :
      [-.014,.014].map(offset=>[edge.x+offset*edge.dy/edge.length,edge.y-offset*edge.dx/edge.length])
    for (const point of candidates) {
      const next = [...points]
      next.splice(edge.index+1,0,[Number(point[0].toFixed(4)),Number(point[1].toFixed(4))])
      const revised = replacePoints(part,next)
      if (generatedDesignPart.safeParse(revised).success) return revised
    }
  }
}

type SweepPart = Extract<GeneratedPart,{shape:'sweep'}>
const projection = { xy:[0,1],xz:[0,2],yz:[1,2] } as const
const sweepLabels = ['X','Y','Z','Radius (m)']
const textureLabels:Record<typeof generatedTextureStyles[number],string> = {
  smooth:'Smooth', 'ash-timber':'Ash grain', limestone:'Fine limestone', porcelain:'Glazed porcelain','brushed-metal':'Brushed metal',
}
function SweepFields({ part,onChange }:{ part:SweepPart;onChange:(part:SweepPart)=>void }) {
  const [plane,setPlane] = useState<keyof typeof projection>('xy')
  const [u,v] = projection[plane]
  const { path,closed,size } = part
  const ready = path.every(point=>point.every(Number.isFinite)) && size.every(value=>value>0)
  const points = path.map(([x,y,z])=>[[x,y,z][u],[x,y,z][v]] as Point)
  const trace = ready ? sampleSweep(path,size,!!closed).map(point=>[point[u]/size[u],point[v]/size[v]] as Point) : []
  const changePoint = (row:number,value:SweepPoint)=>onChange({ ...part,path:path.map((point,index)=>index===row ? value : point) })
  const withinRadius = (value:number,axis:number,radius:number)=>{
    const edge = Math.max(0,Math.floor((.5-radius/size[axis])*1000)/1000)
    return Math.max(-edge,Math.min(edge,value))
  }
  function addPoint() {
    const pairs = path.slice(0,closed ? path.length : -1).map((point,index)=>{
      const next = path[(index+1)%path.length]
      return { index,point:blendSweepPoint(point,next,.5),extent:Math.hypot(...size.map((side,axis)=>(next[axis]-point[axis])*side)) }
    })
    const longest = pairs.sort((a,b)=>b.extent-a.extent)[0]
    const next = [...path]
    next.splice(longest.index+1,0,longest.point.map(value=>Math.round(value*100000)/100000) as SweepPoint)
    onChange({ ...part,path:next })
  }

  return <details className="asset-profile">
    <summary>Edit sweep path</summary>
    <label>Projection<select value={plane} onChange={event=>setPlane(event.currentTarget.value as keyof typeof projection)}>
      <option value="xy">Front · X/Y</option><option value="xz">Top · X/Z</option><option value="yz">Side · Y/Z</option>
    </select></label>
    <AssetProfilePlot points={points} lathe={false} trace={trace} label="Sweep path control points"
      onPoint={(index,[a,b])=>{
        if (!ready) return
        const next:SweepPoint = [...path[index]]
        next[u] = withinRadius(a,u,next[3])
        next[v] = withinRadius(b,v,next[3])
        changePoint(index,next)
      }}/>
    <small>Drag points in the selected view or enter XYZ coordinates. Radius is in meters.</small>
    <label className="check-row"><input type="checkbox" checked={!!closed} disabled={path.length<3}
      onChange={event=>onChange({ ...part,closed:event.currentTarget.checked })}/>Close the loop</label>
    <div className="asset-point-list">
      {path.map((point,row)=><div className="asset-point asset-sweep-point" key={row}>
        {point.map((value,axis)=><AssetNumber key={axis} value={value} label={sweepLabels[axis]+' '+(row+1)}
          min={axis===3 ? sweepRadiusMin : -.5} max={axis===3 ? 4 : .5} step={.001} onValue={nextValue=>{
            const next:SweepPoint = [...point]
            next[axis] = nextValue
            changePoint(row,next)
          }}/>)}
        <button type="button" className="quiet" aria-label={'Remove path point '+(row+1)} disabled={path.length<=(closed ? 3 : 2)}
          onClick={()=>onChange({ ...part,path:path.filter((_,index)=>index!==row) })}>Remove</button>
      </div>)}
    </div>
    <button type="button" className="quiet" disabled={!ready || path.length>=sweepPointLimit} onClick={addPoint}>Add path point</button>
  </details>
}

const terrainCounts = Array.from({length:terrainGridLimit-1},(_,index)=><option key={index} value={index+2}>{index+2}</option>)
function TerrainFields({ part,onChange }:{ part:GeneratedTerrain;onChange:(next:GeneratedTerrain)=>void }) {
  const { heights,trail } = part
  function resize(columns:number,rows:number) {
    const next = resizeTerrainGrid(heights,columns,rows).map(row=>row.map(value=>Math.round(value*1000)/1000))
    onChange({ ...part,heights:next })
  }
  const trailPoints = trail?.points.map(([x,z]):Point=>[x,-z])
  function addWaypoint() {
    if (!trail || trail.points.length>=10) return
    const [longest] = trail.points.slice(0,-1).map(([x,z],index)=>{
      const [nextX,nextZ] = trail.points[index+1]
      return { index,point:[(x+nextX)/2,(z+nextZ)/2] as Point,length:Math.hypot(nextX-x,nextZ-z) }
    }).sort((a,b)=>b.length-a.length)
    if (longest.length<=.008) return
    const points = [...trail.points]
    points.splice(longest.index+1,0,longest.point)
    onChange({ ...part,trail:{ ...trail,points } })
  }
  return <>
    <details className="asset-profile">
      <summary>Shape the terrain</summary>
      <div className="asset-two-fields">
        <label>Height rows<select value={heights.length} onChange={event=>resize(heights[0].length,+event.currentTarget.value)}>
          {terrainCounts}</select></label>
        <label>Height columns<select value={heights[0].length} onChange={event=>resize(+event.currentTarget.value,heights.length)}>
          {terrainCounts}</select></label>
      </div>
      <small>Set heights from 0 to 1. Rows run from −Z to +Z and columns run from −X to +X.</small>
      <div className="asset-terrain-grid" role="group" aria-label="Terrain heights"
        style={{ gridTemplateColumns:`repeat(${heights[0].length}, minmax(3.9rem, 1fr))` }}>
        {heights.flatMap((row,z)=>row.map((height,x)=><input key={z+':'+x} type="number" min={0} max={1} step={.01}
          aria-label={`Height row ${z+1}, column ${x+1}`} value={Number.isFinite(height) ? height : ''} onChange={event=>{
            const value = event.currentTarget.valueAsNumber
            onChange({ ...part,heights:heights.map((row,r)=>r===z ? row.map((old,c)=>c===x ? value : old) : row) })
          }}/>))}
      </div>
    </details>
    <details className="asset-profile">
      <summary>Edit trail</summary>
      {!trail ? <button type="button" className="quiet" onClick={()=>onChange({ ...part,trail:{ points:[[0,-.5],[0,0],[0,.5]],width:1.3 } })}>Add trail</button>
        : <>
          <div className="asset-two-fields">
            <AssetNumber label="Trail width (m)" value={trail.width} min={.55} max={5} step={.05}
              onValue={width=>onChange({ ...part,trail:{ ...trail,width } })}/>
            <label>Trail color<input type="color" value={trail.tint??'#d5bd96'}
              onChange={event=>onChange({ ...part,trail:{ ...trail,tint:event.currentTarget.value } })}/></label>
          </div>
          <AssetProfilePlot points={trailPoints!} lathe={false} trace={trailPoints} label="Trail waypoints in top view"
            onPoint={(index,[x,z])=>onChange({ ...part,trail:{ ...trail,points:trail.points.map((point,i)=>i===index ? [x,-z] : point) } })}/>
          <div className="asset-point-list">
            {trail.points.map(([x,z],index)=><div className="asset-point" key={index}>
              <AssetNumber label={`Trail X ${index+1}`} value={x} min={-.5} max={.5} step={.01}
                onValue={value=>onChange({ ...part,trail:{ ...trail,points:trail.points.map((point,i)=>i===index ? [value,z] : point) } })}/>
              <AssetNumber label={`Trail Z ${index+1}`} value={z} min={-.5} max={.5} step={.01}
                onValue={value=>onChange({ ...part,trail:{ ...trail,points:trail.points.map((point,i)=>i===index ? [x,value] : point) } })}/>
              <button type="button" className="quiet" disabled={trail.points.length<=2} aria-label={`Remove trail point ${index+1}`}
                onClick={()=>onChange({ ...part,trail:{ ...trail,points:trail.points.filter((_,i)=>i!==index) } })}>Remove</button>
            </div>)}
          </div>
          <div className="asset-editor-actions">
            <button type="button" className="quiet" disabled={trail.points.length>=10} onClick={addWaypoint}>Add waypoint</button>
            <button type="button" className="quiet" onClick={()=>onChange({ ...part,trail:undefined })}>Remove trail</button>
          </div>
        </>}
    </details>
  </>
}

export function GeneratedAssetPart({ part,finish,joints,onChange }: {
  part:GeneratedPart; finish:GeneratedDesign['finish']; joints:number; onChange:(part:GeneratedPart)=>void
}) {
  const profilePart = part.shape==='lathe' || part.shape==='extrusion' || part.shape==='water' ? part : undefined
  const points = profilePart && (profilePart.shape==='lathe' ? profilePart.profile : profilePart.outline)
  const insert = profilePart && points && points.length<18 ? nextPoint(profilePart) : undefined
  const texture = generatedPartTexture(part)
  const defaultTexture = generatedPartTexture({ material:part.material })
  const directional = (texture==='ash-timber' || texture==='brushed-metal') &&
    part.shape!=='sweep' && part.shape!=='lathe' && part.shape!=='column' && part.shape!=='ring'
  const editSurface = (update:NonNullable<GeneratedPart['surface']>)=>{
    const surface = { ...part.surface,...update }
    onChange({ ...part,surface:Object.values(surface).some(value=>value!==undefined) ? surface : undefined })
  }
  return <div className="asset-part-fields">
    <label>Part name<input value={part.label??''} maxLength={60} placeholder={partNames[part.shape]}
      onChange={event=>onChange({ ...part,label:event.currentTarget.value || undefined })}/></label>
    <div className="asset-two-fields">
      <label>Shape<select value={part.shape} onChange={event=>onChange(changePartShape(part,event.currentTarget.value as GeneratedPart['shape']))}>
        {generatedShapes.map(shape=><option key={shape} value={shape}>{partNames[shape]}</option>)}
      </select></label>
      {part.shape!=='water' && <label>Material<select value={part.material} onChange={event=>{
        const chosen = event.currentTarget.value
        onChange(part.shape==='terrain' ? { ...part,material:chosen as typeof terrainMaterials[number] } :
          { ...part,material:chosen as typeof generatedMaterials[number] })
      }}>
        {(part.shape==='terrain' ? terrainMaterials : generatedMaterials).map(material=>
          <option key={material} value={material}>{material[0].toUpperCase()+material.slice(1)}</option>)}
      </select></label>}
    </div>
    <div className="asset-tint"><label>Part color<input type="color" value={part.tint??generatedPartColor(part.material,finish)}
      onChange={event=>onChange({ ...part,tint:event.currentTarget.value })}/></label>
      {part.tint && <button type="button" className="quiet" onClick={()=>onChange({ ...part,tint:undefined })}>Use material color</button>}
    </div>
    {part.shape==='water' ? <fieldset className="asset-surface"><legend>Water flow</legend>
      <div className="asset-two-fields">
        <AssetNumber label="Direction (°)" value={part.flow?.direction??defaultWaterFlow.direction} min={0} max={360} step={1}
          onValue={direction=>onChange({ ...part,flow:{ ...part.flow,direction } })}/>
        <AssetNumber label="Speed (m/s)" value={part.flow?.speed??defaultWaterFlow.speed} min={0} max={2} step={.05}
          onValue={speed=>onChange({ ...part,flow:{ ...part.flow,speed } })}/>
        <AssetNumber label="Ripple strength" value={part.flow?.ripple??defaultWaterFlow.ripple} min={0} max={1} step={.05}
          onValue={ripple=>onChange({ ...part,flow:{ ...part.flow,ripple } })}/>
      </div>
    </fieldset> : <fieldset className="asset-surface"><legend>Surface detail</legend>
      <label>Surface texture<select value={part.surface?.texture??''} onChange={event=>{
        const next = event.currentTarget.value as NonNullable<GeneratedPart['surface']>['texture']|''
        editSurface({ texture:next || undefined })
      }}>
        <option value="">Material default · {defaultTexture ? textureLabels[defaultTexture] : 'Smooth'}</option>
        {generatedTextureStyles.map(style=><option key={style} value={style}>{textureLabels[style]}</option>)}
      </select></label>
      {texture && <AssetNumber label="Texture scale" min={.25} max={4} step={.05} value={part.surface?.scale??1}
        onValue={value=>editSurface({ scale:value===1 ? undefined : value })}/>}
      {directional && <label>Grain direction<select value={part.surface?.grain??''} onChange={event=>
        editSurface({ grain:(event.currentTarget.value || undefined) as NonNullable<GeneratedPart['surface']>['grain'] })}>
        <option value="">Along the longest side</option>
        <option value="x">X</option><option value="y">Y</option><option value="z">Z</option>
      </select></label>}
    </fieldset>}
    <fieldset><legend>Center in meters</legend><AssetVector labels={['X','Y','Z']} values={part.at}
      onValue={at=>onChange({ ...part,at })} min={-12} max={12}/></fieldset>
    <fieldset><legend>Size in meters</legend><AssetVector labels={['Width','Height','Depth']} values={part.size}
      onValue={size=>onChange({ ...part,size })} min={.012} max={24}/></fieldset>
    {part.shape!=='water' && part.shape!=='terrain' && joints>0 && <label>Motion joint<select value={part.joint??''} onChange={event=>
      onChange({ ...part,joint:event.currentTarget.value==='' ? undefined : Number(event.currentTarget.value) })}>
      <option value="">Stationary</option>
      {Array.from({length:joints},(_,index)=><option key={index} value={index}>Joint {index+1}</option>)}
    </select></label>}
    {part.shape==='sweep' && <SweepFields part={part} onChange={onChange}/>}
    {part.shape==='terrain' && <TerrainFields part={part} onChange={onChange}/>}
    {profilePart && points && <details className="asset-profile">
      <summary>{profilePart.shape==='lathe' ? 'Edit profile points' : profilePart.shape==='water' ? 'Edit shoreline' : 'Edit outline points'}</summary>
      <AssetProfilePlot points={points} lathe={profilePart.shape==='lathe'} onPoint={(index,point)=>
        onChange(replacePoints(profilePart,points.map((entry,at)=>at===index ? point : entry)))}/>
      <small>Drag a point to reshape it, or enter its coordinates below.</small>
      {profilePart.shape==='extrusion' && <label>Outline plane<select value={profilePart.plane??'xy'} onChange={event=>
        onChange({ ...profilePart,plane:event.currentTarget.value==='xz' ? 'xz' : 'xy' })}>
        <option value="xy">Vertical</option><option value="xz">Horizontal</option>
      </select></label>}
      <div className="asset-point-list">
        {points.map((point,row)=><div className="asset-point" key={row}>
          {point.map((value,index)=><AssetNumber key={index} value={value}
            label={(profilePart.shape==='lathe' ? ['Radius','Height'] : profilePart.shape==='water' || profilePart.plane==='xz' ? ['X','Z'] : ['X','Y'])[index]+' '+(row+1)}
            min={profilePart.shape==='lathe' && index===0 ? 0 : -.5} max={.5} step={.005} onValue={value=>{
              const revised:Point = [...point]
              revised[index] = value
              onChange(replacePoints(profilePart,points.map((item,at)=>at===row ? revised : item)))
            }}/>)}
          <button type="button" className="quiet" aria-label={'Remove point '+(row+1)}
            disabled={points.length<=(profilePart.shape==='lathe' ? 2 : 3)}
            onClick={()=>onChange(replacePoints(profilePart,points.filter((_,at)=>at!==row)))}>Remove</button>
        </div>)}
      </div>
      <button type="button" className="quiet" disabled={!insert} onClick={()=>{ if (insert) onChange(insert) }}>Add point</button>
    </details>}
  </div>
}
