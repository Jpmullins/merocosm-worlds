import { useEffect, useRef } from 'react'
import type { PointerEvent } from 'react'
import { ArrowDown,ArrowLeft,ArrowRight,ArrowUp,Map as MapIcon } from 'lucide-react'
import type { WalkControl,WalkTarget,WorldWalk } from './world-walk.js'

const keys: Record<string,WalkControl> = {
  KeyW:'forward',KeyA:'left',KeyS:'back',KeyD:'right',
  ArrowUp:'lookUp',ArrowDown:'lookDown',ArrowLeft:'lookLeft',ArrowRight:'lookRight',
}
const steps = [
  { id:'forward',label:'Walk forward',Icon:ArrowUp },
  { id:'left',label:'Walk left',Icon:ArrowLeft },
  { id:'back',label:'Walk backward',Icon:ArrowDown },
  { id:'right',label:'Walk right',Icon:ArrowRight },
] as const

export function WorldWalkControls({ walk,target,stop,actionPending }:{ walk:WorldWalk;target?:WalkTarget;stop:()=>void;actionPending?:boolean }) {
  const exit = useRef<HTMLButtonElement>(null)
  const stopWalk = useRef(stop)
  stopWalk.current = stop
  const pointers = useRef(new Map<number,WalkControl>())
  useEffect(() => {
    exit.current?.focus({ preventScroll:true })
    const held = pointers.current
    const clear = () => { walk.keys.clear();walk.buttons.clear();held.clear() }
    const down = (event:KeyboardEvent) => {
      if (walk.suspended || event.altKey || event.ctrlKey || event.metaKey ||
        event.target instanceof HTMLElement && event.target.closest('input,select,textarea,[contenteditable]')) return
      const control = keys[event.code]
      if (control) {
        event.preventDefault()
        walk.keys.add(control)
      } else if (event.code==='KeyE') {
        event.preventDefault()
        if (!event.repeat) walk.inspect?.()
      } else if (event.code==='KeyF') {
        event.preventDefault()
        if (!event.repeat) walk.activate?.()
      } else if (event.key==='Escape') {
        event.preventDefault()
        stopWalk.current()
      }
    }
    const up = (event:KeyboardEvent) => { const control = keys[event.code]; if (control) walk.keys.delete(control) }
    window.addEventListener('keydown',down)
    window.addEventListener('keyup',up)
    window.addEventListener('blur',clear)
    document.addEventListener('visibilitychange',clear)
    return () => {
      clear()
      window.removeEventListener('keydown',down)
      window.removeEventListener('keyup',up)
      window.removeEventListener('blur',clear)
      document.removeEventListener('visibilitychange',clear)
    }
  },[walk])

  function press(event:PointerEvent<HTMLButtonElement>,control:WalkControl) {
    if (event.button!==0 || walk.suspended) return
    event.currentTarget.setPointerCapture(event.pointerId)
    pointers.current.set(event.pointerId,control)
    walk.buttons.add(control)
  }
  function release(event:PointerEvent<HTMLButtonElement>) {
    const held = pointers.current
    const control = held.get(event.pointerId)
    held.delete(event.pointerId)
    if (control && ![...held.values()].includes(control)) walk.buttons.delete(control)
  }

  return <div className="world-walk-controls" role="group" aria-label="Walk controls">
    <div className="world-walk-toolbar">
      <button type="button" className="quiet" ref={exit} onClick={stop}><MapIcon size={16} aria-hidden="true"/> Back to map</button>
      <small>WASD to walk · Drag or use arrow keys to look</small>
    </div>
    <div className="world-walk-aim">
      <span className="world-walk-reticle" aria-hidden="true" data-target={!!target}/>
      {target && <div className="world-walk-actions">
        <button type="button" className="quiet" title="Press E to open" onClick={()=>walk.inspect?.()}>
          <kbd aria-hidden="true">E</kbd> Open {target.title}
        </button>
        {target.control && <button type="button" className="quiet" title="Press F to use the display control"
          aria-keyshortcuts="F" disabled={actionPending} onClick={()=>walk.activate?.()}>
          <kbd aria-hidden="true">F</kbd> {target.control.label}
        </button>}
      </div>}
    </div>
    <div className="world-walk-steps" role="group" aria-label="Move">
      {steps.map(({id,label,Icon}) => <button type="button" key={id} className="quiet" aria-label={label} title={label} data-step={id}
        onPointerDown={event=>press(event,id)} onPointerUp={release} onPointerCancel={release} onLostPointerCapture={release}
        onClick={event=>{ if (event.detail===0) walk.nudge?.(id) }}>
        <Icon size={18} aria-hidden="true"/>
      </button>)}
    </div>
  </div>
}
