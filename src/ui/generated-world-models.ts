import { Box3Helper, BufferGeometry, Color, DoubleSide, DynamicDrawUsage, ExtrudeGeometry, Float32BufferAttribute, Group,
  InstancedBufferAttribute, InstancedMesh, LatheGeometry, Matrix4, Mesh, MeshStandardMaterial, PointLight, Shape, TorusGeometry, Vector2, Vector3 } from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'
import { defaultWaterFlow,generatedPartTexture } from '../shared/generated-design.js'
import { advanceSlide,slideTranslation } from '../shared/generated-slide.js'
import type { DesignFinish, GeneratedDesign, GeneratedJoint, GeneratedLight, GeneratedObject, GeneratedTerrain, GeneratedTexture, GeneratedWater } from '../shared/generated-design.js'
import type { SiteLayout } from '../shared/society.js'
import { artifactUsesReadings,unitArtifactInput } from '../shared/world-artifact.js'
import type { WorldArtifact } from '../shared/world-artifact.js'
import { emptyWorldReadings,objectReadingKey,readingValue,siteReadingKey } from '../shared/world-readings.js'
import type { WorldReadings } from '../shared/world-readings.js'
import { motionObjectKey } from '../shared/world-motion.js'
import type { MotionValues } from '../shared/world-motion.js'
import { generatedSweepGeometry } from './generated-sweep-mesh.js'
import { applyGeneratedSurface,generatedMaterialTile,mapGeneratedSurface } from './generated-surface-textures.js'
import { makeArtifactDisplay } from './artifact-display.js'
import { practicalLightStrength } from './luma-site-lighting.js'
import type { Practical } from './luma-site-lighting.js'
import { animateWaterMaterial,generatedWaterGeometry,makeWaterEnvironment } from './generated-water.js'
import { generatedTerrainGeometry,paintGeneratedTerrain } from './generated-terrain-mesh.js'
import { generatedPlacementHeight,generatedSiteTerrain } from './generated-terrain-layout.js'
import { makePlacedWorldRoute } from './generated-route-motion.js'
import type { RouteGuard } from './generated-route-motion.js'

type Part = GeneratedDesign['parts'][number]
type Material = Part['material']
const tints: Record<DesignFinish,string> = { jade:'#559b86', peach:'#ca8365',glacier:'#547fae',iris:'#8977ad' }
const surfaces: Record<Material,{ color:string; roughness:number; metalness:number }> = {
  ceramic:{ color:'#ece7d7',roughness:.39,metalness:.035 }, enamel:{ color:'#559b86',roughness:.35,metalness:.13 },
  metal:{ color:'#bca481',roughness:.40,metalness:.54 }, wood:{ color:'#b9916c',roughness:.65,metalness:.01 },
  glass:{ color:'#8ccdc4',roughness:.28,metalness:.12 }, light:{ color:'#d4f4e3',roughness:.34,metalness:.03 },
  dark:{ color:'#294952',roughness:.56,metalness:.08 },
  leaf:{ color:'#779c61',roughness:.77,metalness:0 },
  water:{ color:'#20777c',roughness:.23,metalness:.04 },
  earth:{ color:'#83a073',roughness:.96,metalness:0 },
}
const normalColor = new Color('#ffffff'), selectedColor = new Color('#ffe7ab')

function pieceGeometry(part: Part) {
  if (part.shape==='water') return generatedWaterGeometry(part)
  if (part.shape==='terrain') return generatedTerrainGeometry(part)
  if (part.shape==='sweep') {
    const texture = generatedPartTexture(part)
    return generatedSweepGeometry(part,texture && generatedMaterialTile(part,texture))
  }
  const [width,height,depth] = part.size
  const edge = Math.min(width,height,depth)
  if (part.shape==='lathe') {
    const profile = part.profile.map(([radius,y])=>new Vector2(radius,y))
    if (profile[0].x>0) profile.unshift(new Vector2(0,profile[0].y))
    if (profile.at(-1)!.x>0) profile.push(new Vector2(0,profile.at(-1)!.y))
    return new LatheGeometry(profile,40).scale(width,height,depth)
  }
  if (part.shape==='extrusion') {
    const flat = part.plane==='xz'
    const thickness = flat ? height : depth
    const outline = new Shape(part.outline.map(([x,y])=>new Vector2(x*width,y*(flat ? depth : height))))
    outline.closePath()
    const geometry = new ExtrudeGeometry(outline,{ depth:thickness,steps:1,bevelEnabled:false }).translate(0,0,-thickness/2)
    return flat ? geometry.rotateX(Math.PI/2) : geometry
  }
  if (part.shape==='sprig') {
    const positions:number[] = [], uvs:number[] = [], indices:number[] = []
    for (let leaf=0;leaf<36;leaf++) {
      const turn=leaf*2.399963
      const spread=.11+.23*(leaf%9)/8
      const rootX=Math.cos(turn)*spread*width
      const rootZ=Math.sin(turn)*spread*depth
      const length=height*(.46+.54*(.5+.5*Math.sin(leaf*1.31)))
      const from=positions.length/3
      for (let row=0;row<5;row++) {
        const t=row/4
        const widthAt=(.006+.024*Math.sin(Math.PI*t))*width
        const lean=.12*t*t
        for (const side of [-1,1]) {
          positions.push(rootX+Math.cos(turn)*lean*width+Math.sin(turn)*widthAt*side,-height/2+length*(2*t-t*t),
            rootZ+Math.sin(turn)*lean*depth-Math.cos(turn)*widthAt*side)
          uvs.push((side+1)/2,t)
        }
        if (row) {
          const n=from+row*2
          indices.push(n-2,n-1,n,n,n-1,n+1)
        }
      }
    }
    const mesh = new BufferGeometry()
    mesh.setAttribute('position',new Float32BufferAttribute(positions,3))
    mesh.setAttribute('uv',new Float32BufferAttribute(uvs,2))
    mesh.setIndex(indices)
    mesh.computeVertexNormals()
    return mesh
  }
  if (part.shape === 'ring') {
    return new TorusGeometry(.5,Math.min(.13,depth/Math.max(width,height)),10,48)
      .scale(width,height,depth/(2*Math.min(.13,depth/Math.max(width,height))))
      .scale(1/(1+2*Math.min(.13,depth/Math.max(width,height))),1/(1+2*Math.min(.13,depth/Math.max(width,height))),1)
  }
  if (part.shape === 'column') {
    return new LatheGeometry([[.39,-.5],[.47,-.475],[.5,-.387],[.5,-.18],[.429,-.14],
      [.402,.28],[.46,.34],[.46,.40],[.369,.489],[.16,.5],[0,.5]].map(([x,y]) => new Vector2(x,y)),32)
      .scale(width,height,depth)
  }
  if (part.shape === 'arch') {
    const shape = new Shape()
    const half = width/2
    const rise = height*.43
    const foot = -height/2
    const outer = height/2
    const footWidth = width*.135
    shape.moveTo(-half,foot)
    shape.lineTo(-half,outer-rise)
    shape.bezierCurveTo(-half,outer-rise*.23,-half*.64,outer,0,outer)
    shape.bezierCurveTo(half*.64,outer,half,outer-rise*.23,half,outer-rise)
    shape.lineTo(half,foot)
    shape.lineTo(half-footWidth,foot)
    shape.lineTo(half-footWidth,outer-rise)
    shape.bezierCurveTo(half-footWidth,outer-rise*.48,half*.44,outer-rise*.27,0,outer-rise*.27)
    shape.bezierCurveTo(-half*.44,outer-rise*.27,-half+footWidth,outer-rise*.48,-half+footWidth,outer-rise)
    shape.lineTo(-half+footWidth,foot)
    shape.closePath()
    const bevel = Math.min(depth*.12,footWidth*.12,.042)
    return new ExtrudeGeometry(shape,{ depth:depth-2*bevel,curveSegments:16,bevelEnabled:true,
      bevelSize:bevel,bevelThickness:bevel,bevelSegments:3,steps:1 }).center()
  }
  const radius = part.shape === 'panel' ? edge*.19 : part.shape === 'fin' ? edge*.39 : edge*.255
  return new RoundedBoxGeometry(width,height,depth,3,radius)
}

function finishedGeometry(part:Part,texture:GeneratedTexture|undefined) {
  const geometry = pieceGeometry(part)
  return (texture ? mapGeneratedSurface(part,geometry,generatedMaterialTile(part,texture)) : geometry).translate(...part.at)
}

type WaterEnvironment = ReturnType<typeof makeWaterEnvironment>
function createBatches(design: GeneratedDesign,environment:WaterEnvironment) {
  const byFinish = new Map<string,{ geometries:BufferGeometry[]; surface:Material; joint?:number; tint?:string;
    texture?:GeneratedTexture; flow?:GeneratedWater['flow']; terrain?:GeneratedTerrain }>()
  for (const part of design.parts) {
    const tint = part.tint?.toLowerCase()
    const texture = generatedPartTexture(part)
    const flow = part.shape==='water' ? { ...defaultWaterFlow,...part.flow } : undefined
    const terrain = part.shape==='terrain' ? part : undefined
    const terrainKey = terrain?.trail ? JSON.stringify([terrain.at,terrain.size,terrain.trail]) : terrain?.shape
    const key = [part.material,part.joint ?? 'static',tint,texture,flow && JSON.stringify(flow),terrainKey].join('/')
    const batch = byFinish.get(key) ?? { geometries:[],surface:part.material,joint:part.joint,tint,texture,flow,terrain }
    const source = finishedGeometry(part,texture)
    const geometry = source.index ? source.toNonIndexed() : source
    if (geometry !== source) source.dispose()
    batch.geometries.push(geometry)
    byFinish.set(key,batch)
  }
  return [...byFinish.values()].map(({ geometries,surface,joint,tint,texture,flow,terrain }) => {
    const geometry = mergeGeometries(geometries)!
    for (const item of geometries) item.dispose()
    const { material } = partMaterial(surface,design.finish,tint,texture)
    if (flow) animateWaterMaterial(material,flow,environment)
    if (terrain) paintGeneratedTerrain(material,terrain)
    return { geometry,material,joint,terrain:!!terrain,
      emits:surface==='light' && !!design.lights?.length }
  })
}

export function generatedPartColor(surface:Material,finish:DesignFinish) {
  return surface==='enamel' ? tints[finish] : surfaces[surface].color
}
function partMaterial(surface:Material,finish:DesignFinish,tint?:string,texture?:GeneratedTexture) {
  const material = new MeshStandardMaterial({ ...surfaces[surface],
    color:tint??generatedPartColor(surface,finish),
    ...(surface==='glass' && {transparent:true,opacity:.52,depthWrite:false}),
    ...(surface==='water' && {transparent:true,opacity:.8,depthWrite:false}),
    ...(surface==='light' && {emissive:tint??'#80c1ac',emissiveIntensity:.6}),
    ...(surface==='leaf' && {side:DoubleSide}),
  })
  return { material,ready:applyGeneratedSurface(material,texture) }
}

function controlEmission(material:MeshStandardMaterial) {
  material.emissiveIntensity=1.2
  material.customProgramCacheKey=()=>'generated-light-level'
  material.onBeforeCompile=shader=>{
    shader.vertexShader=shader.vertexShader
      .replace('#include <common>','#include <common>\nattribute float worldLightLevel;\nvarying float vWorldLightLevel;')
      .replace('#include <begin_vertex>','#include <begin_vertex>\nvWorldLightLevel = worldLightLevel;')
    shader.fragmentShader=shader.fragmentShader
      .replace('#include <common>','#include <common>\nvarying float vWorldLightLevel;')
      .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance *= vWorldLightLevel;')
  }
}

function moveJoint(joint:GeneratedJoint,elapsed:number,transform:Matrix4,pivot:Matrix4,shift:Matrix4,position?:number) {
  const { at:[x,y,z],axis,seconds:period,amount,motion } = joint
  if (motion==='slide') {
    const preview = 1-Math.abs(elapsed%(2*period)/period-1)
    transform.makeTranslation(...slideTranslation(joint,position??preview))
    return
  }
  const phase = elapsed%period/period*2*Math.PI
  if (motion==='glide') {
    const step=amount*(1-Math.cos(phase))/2
    transform.makeTranslation(axis==='x'?step:0,axis==='y'?step:0,axis==='z'?step:0)
    return
  }
  const angle=motion==='turn'?phase:Math.sin(phase)*amount
  if (axis==='x') transform.makeRotationX(angle)
  else if (axis==='y') transform.makeRotationY(angle)
  else transform.makeRotationZ(angle)
  transform.multiply(shift.makeTranslation(-x,-y,-z)).premultiply(pivot.makeTranslation(x,y,z))
}

export function makeGeneratedAssetFigure(design:GeneratedDesign) {
  const group = new Group()
  const water = makeWaterEnvironment()
  const hasWater = design.parts.some(part=>part.shape==='water')
  const textures:Promise<void>[] = []
  const meshes = design.parts.map((part,index)=>{
    const texture = generatedPartTexture(part)
    const geometry = finishedGeometry(part,texture)
    geometry.computeBoundingBox()
    const { material,ready } = partMaterial(part.material,design.finish,part.tint,texture)
    if (part.shape==='water') animateWaterMaterial(material,part.flow,water)
    if (part.shape==='terrain') paintGeneratedTerrain(material,part)
    if (ready) textures.push(ready)
    const mesh = new Mesh(geometry,material)
    mesh.matrixAutoUpdate = false
    mesh.userData.generatedPart = index
    group.add(mesh)
    return mesh
  })
  const pivot = new Matrix4(), shift = new Matrix4()
  const pose = new Matrix4()
  const moving = design.parts.flatMap((part,index)=>part.joint===undefined ? [] :
    [{ mesh:meshes[index],joint:design.joints![part.joint] }])
  const lamps = (design.lights??[]).map(source=>{
    const light = new PointLight(source.color,source.intensity,source.range)
    light.position.set(...source.at)
    group.add(light)
    return { light,source }
  })
  let elapsed = 0
  let outline:Box3Helper|undefined

  function selectPart(index:number|undefined) {
    if (outline) {
      outline.removeFromParent()
      outline.dispose()
      outline = undefined
    }
    const mesh = index===undefined ? undefined : meshes[index]
    if (mesh?.geometry.boundingBox) {
      outline = new Box3Helper(mesh.geometry.boundingBox,new Color('#277958'))
      mesh.add(outline)
    }
  }
  return {
    group,selectPart,ready:Promise.all(textures),motions:[...(moving.length ? ['Object motion'] : []),...(hasWater ? ['Water ripples'] : [])],
    tick(seconds:number,motion?:string) {
      const step = Math.min(.1,seconds)
      if (!motion || motion==='Water ripples') water.time.value+=step
      if (motion==='Water ripples') return
      elapsed+=step
      for (const { mesh,joint } of moving) {
        moveJoint(joint,elapsed,mesh.matrix,pivot,shift)
        mesh.matrixWorldNeedsUpdate = true
      }
      for (const { light,source } of lamps) if (source.joint!==undefined) {
        moveJoint(design.joints![source.joint],elapsed,pose,pivot,shift)
        light.position.set(...source.at).applyMatrix4(pose)
      }
    },
    dispose() {
      selectPart(undefined)
      for (const mesh of meshes) { mesh.geometry.dispose();mesh.material.dispose() }
    },
  }
}

function artifactNameplate(item:GeneratedObject,artifact:WorldArtifact,linked?:MotionValues) {
  const checks = artifact.blocks.filter(block=>block.type==='check')
  const motion = motionSettings(item,linked)
  const controls = !!(item.motionInputs || linked)
  const summary = controls && (item.route || item.design.joints?.length) ? motion.running?`Motion on · ${motion.rate}×`:'Motion paused'
    : controls && item.design.lights?.length ? `Lamp brightness · ${Math.round(motion.lightTarget*100)}%`
      : checks.length ? checks.filter(block=>block.done).length+' / '+checks.length+' checked' : 'Open in Worlds'
  return { label:controls?'STATION CONTROLS':'WORLD ARTIFACT',summary }
}

function motionSettings(item:GeneratedObject,linked?:MotionValues) {
  const enabled = item.artifact?.blocks.find(block=>block.id===item.motionInputs?.enabled)
  const rate = item.artifact?.blocks.find(block=>block.id===item.motionInputs?.rate)
  const travel = item.artifact?.blocks.find(block=>block.id===item.motionInputs?.travel)
  const light = item.artifact?.blocks.find(block=>block.id===item.motionInputs?.light)
  return {
    running:linked?.enabled??(enabled?.type!=='check'||enabled.done),
    rate:linked?.rate??(rate?.type==='number'?rate.value:1),
    travel:linked?.travel??unitArtifactInput(travel)??0,
    lightTarget:linked?.light??unitArtifactInput(light)??1,
  }
}

// Live artifact revisions share the existing site meshes and animation phase.
export function generatedSiteGeometryKey(layouts:readonly SiteLayout[],editableFloor?:number) {
  return JSON.stringify([editableFloor,layouts.map(site=>[
    site.floor,site.items,site.generated?.map(({ id,x,z,rotation,elevation,terrainAnchor,route,design,artifact })=>
      [id,x,z,rotation,elevation,!!terrainAnchor,route,design,!!artifact]),
  ])])
}
type Instance = { item:GeneratedObject; floor:number; base:Matrix4; editableId?:string;
  elapsed:number;running:boolean;rate:number;travel:number;slides:Map<number,SlideState>
  lightTarget:number;lightLevel:number;glow:number;lamps:{ source:GeneratedLight;fixture:Practical }[]
  route?:ReturnType<typeof makePlacedWorldRoute>; routeChanged:boolean;
  linked?:MotionValues;plaque?:ReturnType<typeof makeArtifactDisplay> }
type SlideState = { position:number;duration:number;changed:boolean;blocked:boolean }
type SlideGuard = (floor:number,id:string,joint:number,from:number,to:number)=>boolean
type ObjectPlayback = { item:GeneratedObject;elapsed:number;slides:ReadonlyMap<number,number>;
  route?:NonNullable<Instance['route']>['playback'] }
export type GeneratedPlayback = { seconds:number;waterSeconds:number;objects:ReadonlyMap<string,ObjectPlayback> }
const noMotionValues:ReadonlyMap<string,MotionValues> = new Map()

function retainedRoute(item:GeneratedObject,previous?:ObjectPlayback) {
  const next = item.route, prior = previous?.item.route, playback = previous?.route
  if (!next || !prior || !playback || next.mode!==prior.mode || (next.offset??0)!==(prior.offset??0) ||
    JSON.stringify(next.points)!==JSON.stringify(prior.points)) return
  const yaw = (next.faceTravel!==false)===(prior.faceTravel!==false)
    ? playback.yaw+(item.rotation-previous.item.rotation)*Math.PI/2 : undefined
  return { phase:playback.phase,yaw }
}

export function makeGeneratedWorldModels(layouts: readonly SiteLayout[], editableFloor?:number,
  linkedMotion:ReadonlyMap<string,MotionValues> = noMotionValues,playback?:GeneratedPlayback,mountHeight?:number) {
  const groups = new Map<string,{ design:GeneratedDesign; instances:Instance[] }>()
  const objects: InstancedMesh<BufferGeometry,MeshStandardMaterial>[] = []
  const placed = new Map<string,Instance>()
  const group = new Group()
  const artifactTargets: Mesh[] = []
  const practicals:Practical[] = []
  const liveDisplays = new Set<Instance>()
  let readings = emptyWorldReadings
  const water = makeWaterEnvironment()
  water.time.value=playback?.waterSeconds??0
  const terrain = generatedSiteTerrain(layouts,mountHeight)
  let waterSurfaces = 0
  const terrainMeshes:InstancedMesh[] = []
  for (const { floor,generated } of layouts) for (const item of generated ?? []) {
    waterSurfaces += item.design.parts.filter(part=>part.shape==='water').length
    const key = JSON.stringify([item.design.finish,item.design.parts.map(({ label:_,...part })=>part),item.design.joints,item.design.lights])
    const batch = groups.get(key) ?? { design:item.design,instances:[] }
    const placementKey = motionObjectKey(floor,item.id)
    const previous = playback?.objects.get(placementKey)
    const matrix = new Matrix4().makeRotationY(item.rotation*Math.PI/2).setPosition(item.x,generatedPlacementHeight(floor,item,terrain),item.z)
    const route = makePlacedWorldRoute(floor,item,terrain,retainedRoute(item,previous))
    if (route) matrix.makeRotationY(route.pose.yaw).setPosition(route.pose.x,route.pose.y,route.pose.z)
    const linked = linkedMotion.get(placementKey)
    const plaque = item.artifact && makeArtifactDisplay(matrix,item.design.size)
    const settings = motionSettings(item,linked)
    const slides = new Map<number,SlideState>()
    item.design.joints?.forEach((joint,index)=>{
      if (joint.motion!=='slide') return
      const prior = previous?.item.design.joints?.[index]
      const saved = JSON.stringify(prior)===JSON.stringify(joint) ? previous?.slides.get(index) : undefined
      slides.set(index,{ position:saved??settings.travel,duration:joint.seconds,changed:false,blocked:false })
    })
    const lamps = item.design.lights?.map(source=>{
      const { at,color,intensity,range,mode } = source
      const fixture:Practical = { position:new Vector3(...at).applyMatrix4(matrix),color:new Color(color),intensity,range,
        level:mode==='dusk' ? 0 : settings.lightTarget }
      practicals.push(fixture)
      return { source,fixture }
    }) ?? []
    const glow = Math.max(0,...lamps.map(({fixture})=>fixture.level??0))
    const instance:Instance = { item,floor,base:matrix,editableId:floor===editableFloor?item.id:undefined,
      elapsed:previous?.elapsed??0,...settings,slides,linked,plaque,lamps,lightLevel:settings.lightTarget,glow,route,routeChanged:false }
    batch.instances.push(instance)
    placed.set(placementKey,instance)
    groups.set(key,batch)
    if (plaque && item.artifact) {
      plaque.update(item.artifact,artifactNameplate(item,item.artifact,linked))
      if (item.artifact.display && artifactUsesReadings(item.artifact,item.artifact.display.blocks)) liveDisplays.add(instance)
      const { screen } = plaque
      screen.userData.generatedArtifact={ floor,id:item.id }
      artifactTargets.push(screen)
      group.add(screen)
    }
  }
  if (!placed.size) return
  const transform = new Matrix4(), pivot = new Matrix4(), shift = new Matrix4(), built = new Matrix4()
  const batches = [...groups.values()].flatMap(({ design,instances }) => createBatches(design,water).map(({ geometry,material,joint,emits,terrain }) => {
    const emission = emits ? new InstancedBufferAttribute(Float32Array.from(instances,instance=>instance.glow),1)
      .setUsage(DynamicDrawUsage) : undefined
    if (emission) {
      geometry.setAttribute('worldLightLevel',emission)
      controlEmission(material)
    }
    const mesh = new InstancedMesh(geometry,material,instances.length)
    mesh.userData.editableIds=instances.map(instance=>instance.editableId)
    mesh.userData.generatedObjects=instances.map(({ floor,item })=>({ floor,id:item.id,artifact:!!item.artifact }))
    mesh.userData.generatedGeometry=true
    const motion = joint !== undefined ? design.joints?.[joint] : undefined
    const routed = instances.some(instance=>instance.route)
    for (const [slot,instance] of instances.entries()) {
      const slide = joint===undefined ? undefined : instance.slides.get(joint)
      if (motion) {
        moveJoint(motion,instance.elapsed,transform,pivot,shift,slide?.position)
        mesh.setMatrixAt(slot,built.multiplyMatrices(instance.base,transform))
      } else mesh.setMatrixAt(slot,instance.base)
    }
    mesh.instanceMatrix.needsUpdate=true
    if (motion || routed) mesh.frustumCulled=false
    else mesh.computeBoundingSphere()
    objects.push(mesh)
    if (terrain) terrainMeshes.push(mesh)
    group.add(mesh)
    return { mesh,motion,joint,instances,emission,routed }
  }))
  let seconds=playback?.seconds??0
  const moving = batches.filter(batch=>batch.motion || batch.routed)
  const animated = [...placed.values()].filter(instance=>instance.route || instance.item.design.joints?.length)
  const routed = animated.filter(instance=>instance.route)
  const lit = [...placed.values()].filter(instance=>instance.lamps.length)
  const luminous = batches.filter(batch=>batch.emission)
  const lightPosition = new Vector3()
  function updateDisplay({ item,floor,plaque,linked }:Instance) {
    if (item.artifact) plaque?.update(item.artifact,artifactNameplate(item,item.artifact,linked),
      source=>readingValue(readings,source,{ floor,objectId:item.id }))
  }
  return {
    group,objects,artifactTargets,practicals,terrain,terrainMeshes,
    get playback():GeneratedPlayback {
      return { seconds,waterSeconds:water.time.value,objects:new Map(animated.map(({floor,item,elapsed,slides,route})=>[
        motionObjectKey(floor,item.id),{ item,elapsed,slides:new Map([...slides].map(([index,slide])=>[index,slide.position])),route:route?.playback },
      ])) }
    },
    get hasLiveDisplays() { return liveDisplays.size>0 },
    sampleReadings() {
      const snapshot = new Map<string,number>([
        [siteReadingKey('routed-objects'),routed.length],
        [siteReadingKey('moving-routes'),routed.filter(item=>item.routeChanged).length],
      ])
      for (const { item,floor,route,slides,lamps,glow } of placed.values()) {
        if (route) {
          snapshot.set(objectReadingKey(floor,item.id,'route-progress'),Math.min(100,Math.floor(route.pose.progress*100)))
          snapshot.set(objectReadingKey(floor,item.id,'route-height'),Math.round((route.pose.y-floor*7-(mountHeight??0))*100)/100)
        }
        if (lamps.length) snapshot.set(objectReadingKey(floor,item.id,'lamp-brightness'),Math.round(glow*100))
        let first = true
        for (const [joint,slide] of slides) {
          const position = Math.round(slide.position*100)
          snapshot.set(objectReadingKey(floor,item.id,'slide-position',joint),position)
          if (first) snapshot.set(objectReadingKey(floor,item.id,'slide-position'),position)
          first=false
        }
      }
      return snapshot
    },
    updateLiveDisplays(snapshot:WorldReadings) {
      readings=snapshot
      for (const instance of liveDisplays) updateDisplay(instance)
    },
    slidePosition(floor:number,id:string,joint:number) { return placed.get(motionObjectKey(floor,id))?.slides.get(joint)?.position??0 },
    routePose(floor:number,id:string) { return placed.get(motionObjectKey(floor,id))?.route?.pose },
    get status() { return { count:placed.size,designs:groups.size,artifacts:artifactTargets.length,draws:objects.length,seconds,
      surfaceTextures:[...new Set(objects.flatMap(mesh=>mesh.material.userData.generatedTexture??[]))].sort(),
      readouts:[...placed.values()].flatMap(({item,floor,plaque})=>plaque?.status ? [{ id:item.id,floor,...plaque.status }] : []),
      slides:animated.flatMap(({item,floor,slides,travel})=>[...slides].map(([joint,slide])=>({
        id:item.id,floor,joint,position:slide.position,target:travel,blocked:slide.blocked,
      }))),
      controlled:animated.filter(({item,linked})=>item.motionInputs||linked).map(({ item,floor,running,rate,elapsed })=>({ id:item.id,floor,running,rate,elapsed })),
      routes:routed.map(({item,floor,route,running,rate})=>({ id:item.id,floor,...route!.pose,blocked:route!.blocked,running,rate })),
      lamps:lit.map(({item,floor,glow,lightTarget})=>({ id:item.id,floor,brightness:glow,target:lightTarget })),
      water:waterSurfaces ? { surfaces:waterSurfaces,seconds:water.time.value,rain:water.rain.value } : undefined,
      terrain:terrain.tiles.size ? { patches:[...terrain.tiles.values()].reduce((count,tiles)=>count+tiles.length,0),
        anchored:[...placed.values()].filter(({item})=>item.terrainAnchor).map(({item,floor,base})=>({ id:item.id,floor,height:base.elements[13] })) } : undefined,
    } },
    updateArtifacts(layouts:readonly SiteLayout[],linkedMotion:ReadonlyMap<string,MotionValues> = noMotionValues) {
      for (const { floor,generated } of layouts) for (const item of generated ?? []) {
        const key = motionObjectKey(floor,item.id)
        const instance = placed.get(key), linked = linkedMotion.get(key)
        if (!instance || instance.item===item && instance.linked?.enabled===linked?.enabled &&
          instance.linked?.rate===linked?.rate && instance.linked?.travel===linked?.travel &&
          instance.linked?.light===linked?.light) continue
        instance.item=item
        instance.linked=linked
        const { running,rate,travel,lightTarget } = motionSettings(item,linked)
        instance.running=running
        instance.rate=rate
        instance.travel=travel
        instance.lightTarget=lightTarget
        if (instance.plaque && item.artifact?.display && artifactUsesReadings(item.artifact,item.artifact.display.blocks)) liveDisplays.add(instance)
        else liveDisplays.delete(instance)
        updateDisplay(instance)
      }
    },
    update(delta:number,animate:boolean,blocked?:SlideGuard,routeBlocked?:RouteGuard) {
      if (!moving.length || delta<=0) return false
      const stepSeconds = Math.min(.1,delta)
      if (animate) seconds+=stepSeconds
      for (const instance of animated) {
        if (animate && instance.running) instance.elapsed+=stepSeconds*instance.rate
        if (instance.route) {
          const { route } = instance
          if (!animate || !instance.running) route.hold()
          instance.routeChanged = animate && instance.running && route.advance(stepSeconds,instance.rate,routeBlocked)
          if (instance.routeChanged) {
            const { x,y,z,yaw } = route.pose
            instance.base.makeRotationY(yaw).setPosition(x,y,z)
            instance.plaque?.reposition()
          }
        }
        for (const [joint,slide] of instance.slides) {
          const next = instance.running ? animate ? advanceSlide(slide.position,instance.travel,stepSeconds,slide.duration,instance.rate)
            : instance.travel : slide.position
          slide.blocked = next!==slide.position && !!blocked?.(instance.floor,instance.item.id,joint,slide.position,next)
          slide.changed = next!==slide.position && !slide.blocked
          if (slide.changed) slide.position=next
        }
      }
      let changed = false
      for (const { mesh,motion,joint,instances } of moving) {
        let moved = false
        for (const [slot,instance] of instances.entries()) {
          const slide = joint===undefined ? undefined : instance.slides.get(joint)
          if (!instance.routeChanged && !(slide ? slide.changed : motion && animate && instance.running)) continue
          if (motion) {
            moveJoint(motion,instance.elapsed,transform,pivot,shift,slide?.position)
            mesh.setMatrixAt(slot,built.multiplyMatrices(instance.base,transform))
          } else mesh.setMatrixAt(slot,instance.base)
          moved=true
        }
        if (moved) {
          mesh.instanceMatrix.needsUpdate=true
          mesh.boundingSphere=null
          changed=true
        }
      }
      return changed
    },
    updateWater(delta:number,wind:number,rain:number,phase:number,animate:boolean) {
      if (!waterSurfaces) return
      if (animate) water.time.value+=Math.min(.1,delta)
      water.wind.value=Math.min(1,wind/18)
      water.rain.value=rain
      water.dusk.value=practicalLightStrength(phase)
    },
    updateLights(delta:number,phase:number,animate:boolean) {
      if (!lit.length) return false
      const night = practicalLightStrength(phase)
      const blend = animate ? Math.min(.1,delta)*8 : 1
      let changed = false, glowChanged = false
      for (const instance of lit) {
        const gap = instance.lightTarget-instance.lightLevel
        instance.lightLevel = Math.abs(gap)<.004 ? instance.lightTarget : instance.lightLevel+gap*blend
        let glow = 0
        for (const { source,fixture } of instance.lamps) {
          const level = instance.lightLevel*(source.mode==='dusk' ? night : 1)
          if (fixture.level!==level) {
            fixture.level=level
            changed=true
          }
          glow=Math.max(glow,level)
          if (source.joint===undefined && !instance.route) continue
          lightPosition.set(...source.at)
          if (source.joint!==undefined) {
            const joint = instance.item.design.joints![source.joint]
            moveJoint(joint,instance.elapsed,transform,pivot,shift,instance.slides.get(source.joint)?.position)
            lightPosition.applyMatrix4(transform)
          }
          lightPosition.applyMatrix4(instance.base)
          if (!fixture.position.equals(lightPosition)) {
            fixture.position.copy(lightPosition)
            changed=true
          }
        }
        if (instance.glow!==glow) {
          instance.glow=glow
          glowChanged=true
        }
      }
      if (glowChanged) for (const { instances,emission } of luminous) {
        instances.forEach((instance,slot)=>emission!.setX(slot,instance.glow))
        emission!.needsUpdate=true
      }
      return changed
    },
    select(id:string|undefined) {
      for (const { mesh,instances } of batches) {
        for (const [slot,instance] of instances.entries()) mesh.setColorAt(slot,id && instance.editableId===id?selectedColor:normalColor)
        mesh.instanceColor!.needsUpdate=true
      }
    },
    dispose() {
      for (const mesh of objects) { mesh.dispose(); mesh.geometry.dispose(); mesh.material.dispose() }
      for (const { plaque } of placed.values()) plaque?.dispose()
    },
  }
}
