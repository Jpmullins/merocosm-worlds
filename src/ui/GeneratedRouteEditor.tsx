import { sampleWorldRoute,worldRoute,worldRoutePointLimit } from '../shared/generated-route.js'
import type { WorldRoute,WorldRoutePoint } from '../shared/generated-route.js'
import { AssetNumber } from './GeneratedAssetPart.js'
import { AssetProfilePlot } from './AssetProfilePlot.js'

const initialRoute:WorldRoute = {
  mode:'loop',seconds:18,points:[[0,0,2.6],[2.6,0,0],[0,0,-2.6],[-2.6,0,0]],
}
const axes = ['X','Height','Z']

export function GeneratedRouteEditor({ route,available,locked,onChange }:{
  route?:WorldRoute;available:boolean;locked:boolean;onChange:(route?:WorldRoute)=>void
}) {
  if (!available) return <p>Choose a prop to animate along a route.</p>
  if (!route) return <button type="button" className="quiet" onClick={()=>onChange(initialRoute)}>Add motion path</button>

  const parsed = worldRoute.safeParse(route)
  const plotWidth = Math.max(8,...route.points.flatMap(([x,,z])=>[Math.abs(x),Math.abs(z)]).filter(Number.isFinite).map(value=>value*2.12))
  const plot = ([x,,z]:readonly number[]):[number,number]=>[x/plotWidth,-z/plotWidth]
  const points = route.points.map(plot)
  const trace = parsed.success ? sampleWorldRoute(parsed.data).map(plot) : points
  const minimum = route.mode==='loop' ? 3 : 2
  const current = route
  function updatePoint(index:number,point:WorldRoutePoint) {
    onChange({ ...current,points:current.points.map((item,i)=>i===index ? point : item) })
  }
  function addPoint() {
    const append = current.mode==='loop' ? current.points.length : current.points.length-1
    const edges = current.points.slice(0,append).map((point,index)=>{
      const next = current.points[(index+1)%current.points.length]
      return { index,length:Math.hypot(...point.map((value,axis)=>next[axis]-value)),point:point.map((value,axis)=>(value+next[axis])/2) as WorldRoutePoint }
    })
    const [longest] = edges.sort((a,b)=>b.length-a.length)
    if (longest.length<.2) return
    const points = [...current.points]
    points.splice(longest.index+1,0,longest.point)
    onChange({ ...current,points })
  }
  return <fieldset className="asset-joint asset-route">
    <legend>Motion path</legend>
    <div className="asset-two-fields">
      <label>Playback<select value={route.mode} onChange={event=>onChange({
        ...route,mode:event.currentTarget.value==='return' ? 'return' : 'loop',
      })}>
        <option value="loop">Loop</option><option value="return">Out and back</option>
      </select></label>
      <AssetNumber label="Cycle time (s)" value={route.seconds} min={3} max={180} step={.5}
        onValue={seconds=>onChange({ ...route,seconds })}/>
      <AssetNumber label="Start offset (%)" value={(route.offset??0)*100} min={0} max={100} step={1}
        onValue={value=>onChange({ ...route,offset:value/100 })}/>
      <label>Orientation<select value={route.faceTravel===false ? 'fixed' : 'follow'} onChange={event=>onChange({
        ...route,faceTravel:event.currentTarget.value==='follow',
      })}>
        <option value="follow">Face direction of travel</option><option value="fixed">Keep placement direction</option>
      </select></label>
    </div>
    <details className="asset-profile" open>
      <summary>Edit waypoints</summary>
      <AssetProfilePlot points={points} trace={trace} lathe={false} label="Motion path in top view"
        onPoint={(index,[x,z])=>updatePoint(index,[Number((x*plotWidth).toFixed(2)),route.points[index][1],Number((-z*plotWidth).toFixed(2))])}/>
      <small>Coordinates are in meters from the prop’s placement.</small>
      <div className="asset-point-list">
        {route.points.map((point,index)=><div className="asset-point asset-route-point" key={index}>
          {point.map((value,axis)=><AssetNumber key={axis} value={value} label={axes[axis]+' '+(index+1)}
            min={axis===1 ? 0 : -42} max={axis===1 ? 18 : 42} step={.1} onValue={value=>{
              const next:WorldRoutePoint = [...point]
              next[axis]=value
              updatePoint(index,next)
            }}/>)}
          <button type="button" className="quiet" disabled={route.points.length<=minimum} aria-label={`Remove waypoint ${index+1}`}
            onClick={()=>onChange({ ...route,points:route.points.filter((_,i)=>i!==index) })}>Remove</button>
        </div>)}
      </div>
      <div className="asset-editor-actions">
        <button type="button" className="quiet" disabled={!parsed.success || route.points.length>=worldRoutePointLimit} onClick={addPoint}>Add waypoint</button>
        <button type="button" className="quiet" disabled={locked} onClick={()=>onChange(undefined)}>Remove path</button>
      </div>
      {locked && <small>Clear the artifact’s run and speed controls before removing this path.</small>}
    </details>
  </fieldset>
}
