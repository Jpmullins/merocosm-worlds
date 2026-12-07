import { useCallback, useEffect, useId, useRef, useState } from 'react'
import { ACESFilmicToneMapping, Box3, DirectionalLight, Group, HemisphereLight, Mesh, MeshStandardMaterial,
  PerspectiveCamera, PlaneGeometry, Raycaster, Scene, Spherical, Vector2, Vector3, WebGLRenderer } from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import type { GalleryEntry } from '../shared/luma-gallery.js'
import { galleryAssetUrl, loadGalleryFigure } from './luma-gallery-preview.js'

type Figure = Awaited<ReturnType<typeof loadGalleryFigure>> & { selectPart?: (part:number|undefined)=>void }
type FigureLoader = () => Promise<Figure>
type Stage = { mount: (asset: Figure, preserveView: boolean) => void; clear: () => void; reset: () => void; rotate: (key: string) => void
  pick: (x:number,y:number)=>number|undefined; highlight:(part:number|undefined)=>void }
const viewOffset = new Vector3(5.8, 3.75, 7.2)

export function LumaAssetPreview({ entry, loadFigure = loadGalleryFigure, preserveView = false }: {
  entry: GalleryEntry; loadFigure?: typeof loadGalleryFigure; preserveView?: boolean
}) {
  const load = useCallback(()=>loadFigure(entry),[entry,loadFigure])
  return <AssetPreview assetId={entry.id} loadFigure={load} poster={galleryAssetUrl(entry.thumbnail)} preserveView={preserveView}/>
}

export function AssetPreview({ assetId,loadFigure,poster,preserveView=false,activePart,onSelectPart }: {
  assetId:string; loadFigure:FigureLoader; poster?:string; preserveView?:boolean
  activePart?:number; onSelectPart?:(part:number)=>void
}) {
  const hintId = useId()
  const host = useRef<HTMLDivElement>(null)
  const stage = useRef<Stage>(undefined)
  const part = useRef(activePart)
  part.current = activePart
  const held = useRef<{x:number;y:number;pointer:number}>(undefined)
  const [loaded, setLoaded] = useState<{ id:string; loader:FigureLoader }>()
  const [error, setError] = useState('')
  const [motions, setMotions] = useState<string[]>([])
  const [motion, setMotion] = useState('')
  const [playing, setPlaying] = useState(false)
  const playback = useRef('')
  playback.current = playing ? motion : ''
  const ready = loaded?.id === assetId && loaded.loader === loadFigure
  const showing = ready || preserveView && loaded?.id === assetId

  useEffect(() => {
    const container = host.current
    if (!container) return
    let renderer: WebGLRenderer
    try { renderer = new WebGLRenderer({ antialias: true }) }
    catch { setError('A 3D preview is unavailable on this device.'); return }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
    renderer.setClearColor('#dce8e5')
    renderer.toneMapping = ACESFilmicToneMapping
    renderer.shadowMap.enabled = true
    container.appendChild(renderer.domElement)
    const scene = new Scene()
    scene.add(new HemisphereLight('#f0fffc', '#9cad8b', 1.94))
    const sun = new DirectionalLight('#fff0d5', 2.7)
    sun.position.set(-4, 8, 5)
    sun.castShadow = true
    sun.shadow.mapSize.set(1024, 1024)
    sun.shadow.normalBias = .016
    sun.shadow.bias = -.00023
    sun.shadow.camera.left = sun.shadow.camera.bottom = -4
    sun.shadow.camera.right = sun.shadow.camera.top = 4
    sun.shadow.camera.far = 22
    sun.shadow.camera.updateProjectionMatrix()
    scene.add(sun)
    const floor = new Mesh(new PlaneGeometry(160, 160), new MeshStandardMaterial({ color: '#b1c9bd', roughness: .92 }))
    floor.rotation.x = -Math.PI / 2
    floor.position.y = -.028
    floor.receiveShadow = true
    scene.add(floor)
    const turntable = new Group()
    scene.add(turntable)
    const camera = new PerspectiveCamera(38, 1, .05, 180)
    const controls = new OrbitControls(camera, renderer.domElement)
    controls.enablePan = false
    controls.enableDamping = true
    controls.minDistance = 3
    controls.maxDistance = 25
    controls.maxPolarAngle = Math.PI * .49
    const focus = new Vector3(0, .85, 0)
    let figure: Figure | undefined, frame = 0, last = performance.now(), dirty = true, elapsed = 0
    const cameraChanged = () => { dirty = true }
    controls.addEventListener('change', cameraChanged)

    function reset() {
      camera.position.copy(focus).add(viewOffset)
      controls.target.copy(focus)
      controls.update()
      dirty = true
    }
    function clear() {
      if (figure) {
        turntable.remove(figure.group)
        figure.dispose()
      }
      figure = undefined
      elapsed = 0
      delete container!.dataset.motionSeconds
      dirty = true
    }
    stage.current = {
      mount(next, preserveView) {
        const keepView = preserveView && !!figure
        const previousHeight = focus.y
        clear()
        figure = next
        const bounds = next.bounds ?? new Box3().setFromObject(next.group, true)
        const center = bounds.getCenter(new Vector3()), size = bounds.getSize(new Vector3())
        const scale = 4.75 / Math.max(.01, size.x, size.y, size.z)
        turntable.scale.setScalar(scale)
        turntable.position.set(-center.x * scale, -(bounds.isEmpty() ? 0 : bounds.min.y) * scale, -center.z * scale)
        focus.y = Math.max(.24, size.y * scale * .5)
        next.group.traverse(object => {
          if (!(object instanceof Mesh) || [object.material].flat().some(material => material.transparent)) return
          object.castShadow = object.receiveShadow = true
        })
        turntable.add(next.group)
        if (keepView) {
          camera.position.y += focus.y - previousHeight
          controls.target.copy(focus)
          controls.update()
        } else reset()
      },
      clear, reset,
      highlight(index) { figure?.selectPart?.(index);dirty = true },
      pick(x,y) {
        const box = renderer.domElement.getBoundingClientRect()
        camera.updateMatrixWorld()
        turntable.updateMatrixWorld(true)
        const ray = new Raycaster()
        ray.setFromCamera(new Vector2((x-box.left)/box.width*2-1,1-(y-box.top)/box.height*2),camera)
        return ray.intersectObject(turntable,true).find(hit=>Number.isInteger(hit.object.userData.generatedPart))?.object.userData.generatedPart
      },
      rotate(key) {
        const offset = new Spherical().setFromVector3(camera.position.clone().sub(controls.target))
        if (key === 'ArrowLeft') offset.theta -= Math.PI / 12
        if (key === 'ArrowRight') offset.theta += Math.PI / 12
        if (key === 'ArrowUp') offset.phi = Math.max(.18, offset.phi - Math.PI / 16)
        if (key === 'ArrowDown') offset.phi = Math.min(controls.maxPolarAngle, offset.phi + Math.PI / 16)
        if (key === '+' || key === '=') offset.radius = Math.max(controls.minDistance, offset.radius / 1.22)
        if (key === '-') offset.radius = Math.min(controls.maxDistance, offset.radius * 1.22)
        camera.position.setFromSpherical(offset).add(controls.target)
        controls.update()
        dirty = true
      },
    }
    reset()
    const resize = new ResizeObserver(() => {
      const width = container.clientWidth || 1, height = container.clientHeight || 1
      renderer.setSize(width, height, false)
      camera.aspect = width / height
      camera.updateProjectionMatrix()
      dirty = true
    })
    resize.observe(container)
    function draw(now: number) {
      frame = requestAnimationFrame(draw)
      const seconds = Math.min(.05, (now - last) / 1000)
      last = now
      if (figure?.tick && playback.current) {
        figure.tick(seconds, playback.current)
        elapsed += seconds
        container!.dataset.motionSeconds = elapsed.toFixed(2)
        dirty = true
      }
      if (controls.update() || dirty) {
        renderer.render(scene, camera)
        dirty = false
      }
    }
    frame = requestAnimationFrame(draw)
    return () => {
      resize.disconnect()
      cancelAnimationFrame(frame)
      clear()
      stage.current = undefined
      controls.removeEventListener('change', cameraChanged)
      controls.dispose()
      sun.shadow.dispose()
      floor.geometry.dispose()
      floor.material.dispose()
      renderer.dispose()
      renderer.forceContextLoss()
      renderer.domElement.remove()
    }
  }, [])

  useEffect(() => {
    const activeStage = stage.current
    if (!activeStage) return
    let cancelled = false
    setPlaying(false)
    setError('')
    if (!preserveView) {
      setLoaded(undefined)
      activeStage.clear()
    }
    void loadFigure().then(figure => {
      if (cancelled) { figure.dispose(); return }
      activeStage.mount(figure, preserveView)
      activeStage.highlight(part.current)
      setMotions(figure.motions ?? [])
      setMotion(figure.motions?.[0] ?? '')
      setLoaded({ id:assetId, loader:loadFigure })
    }, () => {
      if (!cancelled) setError('The model could not load.')
    })
    return () => { cancelled = true }
  }, [assetId,loadFigure,preserveView])

  useEffect(()=>{ stage.current?.highlight(activePart) },[activePart])

  return <>
    <div className="luma-preview-frame">
      <div ref={host} className="luma-preview-canvas" tabIndex={0} role="region" aria-label="3D asset preview"
        data-asset={ready ? assetId : undefined} aria-describedby={hintId}
        onPointerDown={event=>{
          if (onSelectPart && event.isPrimary && event.button===0) held.current={x:event.clientX,y:event.clientY,pointer:event.pointerId}
        }}
        onPointerCancel={()=>{ held.current=undefined }}
        onPointerUp={event=>{
          const start = held.current
          held.current = undefined
          if (!onSelectPart || !start || start.pointer!==event.pointerId || Math.hypot(event.clientX-start.x,event.clientY-start.y)>5) return
          const picked = stage.current?.pick(event.clientX,event.clientY)
          if (picked!==undefined) onSelectPart(picked)
        }}
        onKeyDown={event => {
          if (!['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', '=', '+', '-'].includes(event.key)) return
          event.preventDefault()
          stage.current?.rotate(event.key)
        }} />
      {!showing && <div className="luma-preview-poster">{poster && <img src={poster} alt="" />}
        <span role="status">{error || 'Loading 3D model…'}</span>
      </div>}
      {showing && !ready && <span className="luma-preview-update" role="status">{error || 'Updating 3D model…'}</span>}
    </div>
    <div className="luma-preview-controls">
      <button className="quiet" type="button" disabled={!showing} onClick={() => stage.current?.reset()}>Reset view</button>
      {ready && motions.length > 0 && <>
        {motions.length > 1 && <select aria-label="Animation clip" value={motion} onChange={event => setMotion(event.currentTarget.value)}>
          {motions.map(clip => <option key={clip} value={clip}>{clip}</option>)}
        </select>}
        <button className="quiet" type="button" onClick={() => setPlaying(!playing)}>{playing ? 'Pause motion' : 'Play motion'}</button>
      </>}
    </div>
    <p className="luma-preview-hint" id={hintId}>Drag or use the arrow keys to orbit. Scroll or use + and − to zoom.</p>
  </>
}
