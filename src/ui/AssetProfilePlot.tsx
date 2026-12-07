import { useEffect,useRef,useState } from 'react'

type Point = [number,number]
const padding = 24
function layout(width:number,height:number,lathe:boolean) {
  const extent = lathe ? .5 : 1
  const scale = Math.max(1,Math.min((width-2*padding)/extent,height-2*padding))
  const origin = (width-extent*scale)/2 + (lathe ? 0 : scale/2)
  return { x:origin,y:height/2,scale }
}

export function AssetProfilePlot({ points,lathe,trace,label,onPoint }: {
  points:readonly Point[]; lathe:boolean; trace?:readonly Point[]; label?:string; onPoint:(index:number,point:Point)=>void
}) {
  const canvas = useRef<HTMLCanvasElement>(null)
  const drag = useRef<{index:number;pointer:number}>(undefined)
  const [active,setActive] = useState<number>()
  const [size,setSize] = useState({ width:0,height:0 })

  useEffect(()=>{
    const element = canvas.current
    if (!element) return
    const observer = new ResizeObserver(([entry])=>setSize({ width:entry.contentRect.width,height:entry.contentRect.height }))
    observer.observe(element)
    return ()=>observer.disconnect()
  },[])

  useEffect(()=>{
    const element = canvas.current, context = element?.getContext('2d')
    const { width,height } = size
    if (!element || !context || !width || !height) return
    const pixels = Math.min(window.devicePixelRatio,2)
    element.width = Math.round(width*pixels)
    element.height = Math.round(height*pixels)
    context.setTransform(pixels,0,0,pixels,0,0)
    const { x,y,scale } = layout(width,height,lathe)
    const left = lathe ? x : x-scale/2
    context.fillStyle = '#eff5f0'
    context.fillRect(0,0,width,height)
    context.strokeStyle = '#d6e2d9'
    context.beginPath()
    for (let step=0;step<=8;step++) {
      const guide = y-scale/2+step*scale/8
      context.moveTo(left,guide)
      context.lineTo(x+scale/2,guide)
    }
    for (let step=0;step<=(lathe?4:8);step++) {
      const guide = left+step*scale/8
      context.moveTo(guide,y-scale/2)
      context.lineTo(guide,y+scale/2)
    }
    context.stroke()
    context.strokeStyle = '#96b0a2'
    context.beginPath()
    context.moveTo(x,y-scale/2)
    context.lineTo(x,y+scale/2)
    context.stroke()
    if (points.some(point=>!point.every(Number.isFinite))) return
    context.beginPath()
    for (const [index,[a,b]] of (trace??points).entries()) {
      const px = x+a*scale, py = y-b*scale
      if (index===0) context.moveTo(px,py)
      else context.lineTo(px,py)
    }
    if (lathe) {
      context.lineTo(x,y-points.at(-1)![1]*scale)
      context.lineTo(x,y-points[0][1]*scale)
    }
    if (!trace) {
      context.closePath()
      context.fillStyle = '#cadfd0'
      context.fill()
    }
    context.strokeStyle = '#3a7d61'
    context.lineWidth = 1.6
    context.stroke()
    for (const [index,[a,b]] of points.entries()) {
      context.beginPath()
      context.arc(x+a*scale,y-b*scale,index===active?6:4,0,2*Math.PI)
      context.fillStyle = index===active ? '#1a654c' : '#fff'
      context.fill()
      context.stroke()
    }
  },[size,points,lathe,trace,active])

  const choose = (px:number,py:number,rect:DOMRect)=>{
    const { x,y,scale } = layout(rect.width,rect.height,lathe)
    let index:number|undefined, nearest = 14
    for (const [at,[a,b]] of points.entries()) {
      const distance = Math.hypot(px-rect.left-x-a*scale,py-rect.top-y+b*scale)
      if (distance<nearest) { nearest=distance;index=at }
    }
    return index
  }

  return <canvas className="asset-profile-plot" ref={canvas} role="img"
    aria-label={label??(lathe ? 'Turned profile control points' : 'Extruded outline control points')}
    onPointerDown={event=>{
      if (!event.isPrimary || event.button!==0) return
      const index = choose(event.clientX,event.clientY,event.currentTarget.getBoundingClientRect())
      if (index===undefined) return
      drag.current={ index,pointer:event.pointerId }
      setActive(index)
      event.currentTarget.setPointerCapture(event.pointerId)
    }}
    onPointerMove={event=>{
      if (drag.current?.pointer!==event.pointerId) return
      const { index } = drag.current
      const rect = event.currentTarget.getBoundingClientRect()
      const { x,y,scale } = layout(rect.width,rect.height,lathe)
      const minX = lathe ? 0 : -.5
      const minY = lathe && index>0 ? Math.ceil((points[index-1][1]+.004000001)*1000)/1000 : -.5
      const maxY = lathe && index+1<points.length ? Math.floor((points[index+1][1]-.004000001)*1000)/1000 : .5
      const nextX = Math.round((event.clientX-rect.left-x)/scale*1000)/1000
      const nextY = Math.round((y-event.clientY+rect.top)/scale*1000)/1000
      const height = minY<=maxY ? Math.max(minY,Math.min(maxY,nextY)) : points[index][1]
      onPoint(index,[Math.max(minX,Math.min(.5,nextX)),height])
    }}
    onLostPointerCapture={()=>{ drag.current=undefined;setActive(undefined) }}/>
}
