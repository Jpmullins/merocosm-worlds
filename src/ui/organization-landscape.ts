import { BoxGeometry, BufferGeometry, Float32BufferAttribute, Group, InstancedMesh, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, Quaternion, Vector3 } from 'three'
import type { Material } from 'three'
import { isLumaFacade } from '../shared/luma-assets.js'
import { isModularFacade, modularFootprint } from '../shared/luma-architecture-kit.js'
import type { SocietyNode } from '../shared/society.js'
import { lumaGrounds } from './luma-grounds.js'
import type { GroundRect } from './luma-grounds.js'
import { nodePosition } from './organization-map-layout.js'
import { cutLandRects, turfSurfaceHeight } from './luma-site-layout.js'
import { greenbeltGround, makeGreenbelt } from './luma-greenbelt.js'
import { makeGardenInstances } from './organization-place-models.js'
import type { PlaceLibrary } from './organization-place-models.js'

export type Landscape = 'city' | 'garden' | 'bare'
type Rect = GroundRect
/** Streets occupy empty coordinate bands, so freely arranged buildings are never cut through. */
export function landscapeLayout(nodes: SocietyNode[], style: Landscape, siteBounds: readonly GroundRect[] = []) {
  const plots = nodes.map((node, index) => {
    const asset = node.appearance?.asset, agent = node.kind === 'agent'
    const half = agent ? 3 : node.kind === 'community' || node.appearance?.layout === 'district' && !asset ? 9 : 5.5
    const footprint = !agent && isModularFacade(asset) ? modularFootprint(asset, node.appearance?.rotation ?? 0) : undefined
    return { ...nodePosition(node, index, nodes.length), agent, halfX: footprint ? footprint.width/2 : half, halfZ: footprint ? footprint.depth/2 : half }
  })
  const grounds: Rect[] = [], roads: Rect[] = [], pads: Rect[] = []
  if (style === 'bare') return { grounds, roads, pads }
  const floors = new Map<number, typeof plots>()
  for (const plot of plots) { const list = floors.get(plot.floor) ?? []; list.push(plot); floors.set(plot.floor, list); if (!plot.agent) pads.push({ ...plot, width: plot.halfX * 2 + 2, depth: plot.halfZ * 2 + 2 }) }
  const extents = new Map(siteBounds.map(box => [box.floor, box]))
  for (const floor of extents.keys()) if (!floors.has(floor)) floors.set(floor, [])
  for (const [floor, places] of floors) {
    const extent = extents.get(floor)
    const minX = Math.min(extent ? extent.x - extent.width/2 : Infinity, ...places.map(p => p.x - p.halfX)) - 10
    const maxX = Math.max(extent ? extent.x + extent.width/2 : -Infinity, ...places.map(p => p.x + p.halfX)) + 10
    const minZ = Math.min(extent ? extent.z - extent.depth/2 : Infinity, ...places.map(p => p.z - p.halfZ)) - 10
    const maxZ = Math.max(extent ? extent.z + extent.depth/2 : -Infinity, ...places.map(p => p.z + p.halfZ)) + 10
    grounds.push({ x: (minX + maxX) / 2, z: (minZ + maxZ) / 2, floor, width: maxX - minX, depth: maxZ - minZ })
    function gaps(axis: 'x' | 'z') {
      if (!places.length) return []
      const intervals = places.map(p => {
        const half = axis === 'x' ? p.halfX : p.halfZ
        return [p[axis] - half - 1, p[axis] + half + 1]
      }).sort((a, b) => a[0] - b[0])
      const result: { center: number; width: number }[] = []; let edge = intervals[0][1]
      for (const [start, end] of intervals.slice(1)) { if (start - edge >= 4) result.push({ center: (start + edge) / 2, width: Math.min(style === 'garden' ? 2 : 4, start - edge - 1) }); edge = Math.max(edge, end) }
      // Keep the most useful corridors in a huge view, rather than drawing thousands of thin streets.
      const stride = Math.max(1, Math.ceil(result.length / 64)); return result.filter((_, i) => i % stride === 0)
    }
    for (const gap of gaps('x')) roads.push({ x: gap.center, z: (minZ + maxZ) / 2, floor, width: gap.width, depth: maxZ - minZ })
    for (const gap of gaps('z')) roads.push({ x: (minX + maxX) / 2, z: gap.center, floor, width: maxX - minX, depth: gap.width })
  }
  return { grounds, roads, pads }
}

export function campusLayout(nodes: SocietyNode[], style: Landscape, water: readonly GroundRect[] = []) {
  return style !== 'bare' && (water.length || nodes.some(node => isLumaFacade(node.appearance?.asset) || node.appearance?.asset === 'luma/tram-station' ||
    node.appearance?.asset === 'luma/field-outpost' || isModularFacade(node.appearance?.asset))) ? lumaGrounds(nodes, water) : undefined
}

export function makeLandscape(nodes: SocietyNode[], style: Landscape, campus = campusLayout(nodes, style), siteBounds: readonly GroundRect[] = [], water: readonly GroundRect[] = [],
  landscapeContext?: { greenbelt: boolean; library?: PlaceLibrary }) {
  const layout = landscapeLayout(nodes, style, siteBounds); const group = new Group(); const geometry = new BoxGeometry(1, 1, 1); const materials: Material[] = []; const meshes: InstancedMesh[] = []
  function layer(pieces: Rect[], color: string, y: number, thickness: number, turf = false) {
    const rects = water.length ? cutLandRects(pieces,water) : pieces
    if (!rects.length) return
    const material = new MeshStandardMaterial({ color, roughness: 1 }); materials.push(material)
    if (turf) paintTurf(material)
    const mesh = new InstancedMesh(geometry, material, rects.length); const matrix = new Matrix4()
    rects.forEach((rect, i) => { matrix.makeScale(rect.width, thickness, rect.depth); matrix.setPosition(rect.x, rect.floor * 7 + y, rect.z); mesh.setMatrixAt(i, matrix) })
    mesh.computeBoundingSphere(); group.add(mesh); meshes.push(mesh)
  }
  const core = layout.grounds.find(rect => rect.floor === 0)
  const plateau = landscapeContext?.greenbelt && style === 'garden' && greenbeltGround(core, campus ? [
    ...campus.aprons, ...campus.weatherStations, ...campus.walks, ...campus.plazas, ...campus.tramLines.map(line => line.track),
  ] : [])
  const greenbelt = plateau ? makeGreenbelt(plateau) : undefined
  const terrain = plateau ? layout.grounds.map(rect => rect === core ? plateau : rect) : layout.grounds
  const turf = style === 'garden' ? '#79a06c' : '#66896e'
  const woodland = greenbelt && landscapeContext?.library ? makeGardenInstances(greenbelt.trees, landscapeContext.library) : undefined
  if (greenbelt) {
    const material = new MeshStandardMaterial({ color: turf, vertexColors: true, roughness: 1 })
    paintTurf(material)
    materials.push(material)
    group.add(new Mesh(greenbelt.geometry, material))
  }
  let shade: BufferGeometry | undefined
  if (woodland && greenbelt) {
    group.add(woodland.group)
    const mesh = makeShade(greenbelt.trees.length)
    const normal = greenbelt.geometry.attributes.normal
    const up = new Vector3(0, 1, 0), slope = new Vector3(), position = new Vector3(), size = new Vector3()
    const alignment = new Quaternion(), matrix = new Matrix4()
    greenbelt.trees.forEach(({ position: root, width, depth, elevation, surfaceIndex }, index) => {
      slope.fromBufferAttribute(normal, surfaceIndex).normalize()
      alignment.setFromUnitVectors(up, slope)
      position.set(root.x - .48, elevation + .30, root.z - .29)
      size.set(width * .66, 1, depth * .60)
      matrix.compose(position, alignment, size)
      mesh.setMatrixAt(index, matrix)
    })
    mesh.computeBoundingSphere()
  }
  const turfDepth = .45
  layer(terrain, turf, turfSurfaceHeight - turfDepth / 2, turfDepth, !!campus || !!greenbelt)
  layer(layout.roads, style === 'garden' ? '#d2c4a2' : '#53616b', -.055, .035)
  layer(layout.pads, style === 'garden' ? '#9cb88a' : '#c0c6bd', -.025, .04)
  function makeShade(count: number) {
    shade ??= softShade()
    const material = new MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false })
    materials.push(material)
    const mesh = new InstancedMesh(shade, material, count)
    meshes.push(mesh)
    group.add(mesh)
    return mesh
  }
  if (campus) {
    layer(campus.walks, '#d1cbb6', .014, .039)
    layer(campus.plazas, '#e1dbc7', .03, .042)
    const joints: Rect[] = []
    for (const walk of campus.walks) {
      const horizontal = walk.width > walk.depth
      const length = horizontal ? walk.width : walk.depth
      const repeats = Math.max(0, Math.floor((length - 1.3) / 1.75))
      for (let i = 0; i < repeats; i++) {
        const along = (i - (repeats - 1) / 2) * 1.75
        joints.push({ x: walk.x + (horizontal ? along : 0), z: walk.z + (horizontal ? 0 : along),
          floor: walk.floor, width: horizontal ? .027 : walk.width, depth: horizontal ? walk.depth : .027 })
      }
    }
    layer(joints, '#aaa68f', .035, .005)

    const shading = campus.garden.filter(part => part.asset !== 'luma/path-light' && !part.elevation)
    if (shading.length) {
      const mesh = makeShade(shading.length)
      const matrix = new Matrix4()
      shading.forEach(({ position, width }, index) => {
        matrix.makeScale(width * .66, 1, width * .55)
        matrix.setPosition(position.x - .20, position.floor * 7 + .037, position.z - .13)
        mesh.setMatrixAt(index, matrix)
      })
      mesh.computeBoundingSphere()
    }
  }
  return { group, campus, corridors: layout.roads.length, plots: layout.pads.length, waterCuts: water.length,
    horizon: greenbelt && { near: greenbelt.fogStart, far: greenbelt.fogEnd },
    greenbeltInstances: woodland?.instances ?? 0,
    greenbeltTriangles: (greenbelt?.geometry.index?.count ?? 0) / 3,
    tick(seconds: number) { woodland?.tick(seconds) },
    dispose() {
      for (const mesh of meshes) mesh.dispose()
      geometry.dispose()
      shade?.dispose()
      greenbelt?.geometry.dispose()
      woodland?.dispose()
      for (const material of materials) material.dispose()
    } }
}

function softShade() {
  const vertices: number[] = [], colors: number[] = [], indices: number[] = []
  const steps = 24, rings = [[0, .27], [.39, .24], [.71, .10], [1, 0]]
  rings.forEach(([radius, opacity], ring) => {
    for (let i = 0; i < steps; i++) {
      const theta = 2 * Math.PI * i / steps
      vertices.push(radius * Math.cos(theta), 0, radius * Math.sin(theta))
      colors.push(.044, .080, .061, opacity)
      if (ring) {
        const inner = (ring - 1) * steps, outer = ring * steps, next = (i + 1) % steps
        indices.push(inner + i, outer + next, outer + i, inner + i, inner + next, outer + next)
      }
    }
  })
  const shape = new BufferGeometry()
  shape.setAttribute('position', new Float32BufferAttribute(vertices, 3))
  shape.setAttribute('color', new Float32BufferAttribute(colors, 4))
  shape.setIndex(indices)
  return shape
}

function paintTurf(material: MeshStandardMaterial) {
  material.onBeforeCompile = shader => {
    shader.vertexShader = 'varying vec2 turfGround;\n' + shader.vertexShader.replace('#include <begin_vertex>', `
      #include <begin_vertex>
      vec4 turfPoint = vec4(position, 1.);
      #ifdef USE_INSTANCING
        turfPoint = instanceMatrix * turfPoint;
      #endif
      turfGround = (modelMatrix * turfPoint).xz;
    `)
    shader.fragmentShader = `
      varying vec2 turfGround;
      float turfSeed(vec2 cell) {
        return fract(sin(dot(cell, vec2(121.9, 312.6))) * 31411.986);
      }
      float turfNoise(vec2 point) {
        vec2 cell = floor(point);
        vec2 part = smoothstep(0., 1., fract(point));
        return mix(mix(turfSeed(cell), turfSeed(cell + vec2(1., 0.)), part.x),
                   mix(turfSeed(cell + vec2(0., 1.)), turfSeed(cell + vec2(1., 1.)), part.x), part.y);
      }
    ` + shader.fragmentShader.replace('#include <color_fragment>', `
      #include <color_fragment>
      float broadTurf = turfNoise(turfGround * 0.29);
      float grassGrain = turfNoise(turfGround * 2.5);
      diffuseColor.rgb *= mix(vec3(0.87, 0.91, 0.83), vec3(1.12, 1.08, 1.03), broadTurf * 0.73 + grassGrain * 0.27);
    `)
  }
  material.customProgramCacheKey = () => 'luma-campus-turf'
}
