import { lumaRoomForPlace } from '../shared/luma-assets.js'
import type { LumaAssetId, LumaRoomStyle } from '../shared/luma-assets.js'
import { roomFurnishingCatalog } from '../shared/room-furnishing-catalog.js'
import type { RoomFurnishingAsset } from '../shared/room-furnishing-catalog.js'
import { furnishingsOnFloor } from '../shared/society.js'
import type { SocietyNode } from '../shared/society.js'
import conservatoryRoom from '../shared/luma-conservatory-room.json' with { type: 'json' }
import coastalLabRoom from '../shared/luma-coastal-lab-room.json' with { type: 'json' }
import windwardAirRoom from '../shared/luma-windward-air-room.json' with { type: 'json' }
import seedLabRoom from '../shared/luma-seed-lab-room.json' with { type: 'json' }

export type LumaRoomPart = {
  asset: LumaAssetId
  x: number
  z: number
  width: number
  height: number
  rotation: number
  y: number
}

/** Rendered furniture and room navigation use the same placements. */
const specialty = {
  'habitat-grow': { station: 'luma/cultivation-station', rack: 'luma/seedling-rack', height: 1.95, wallHeight: 2.91 },
  'habitat-logistics': { station: 'luma/dispatch-station', rack: 'luma/dispatch-rack', height: 1.96, wallHeight: 2.36 },
  'habitat-optics': { station: 'luma/optics-station', rack: 'luma/optical-archive', height: 2.06, wallHeight: 2.26 },
} as const
type RoomPreset = { asset: RoomFurnishingAsset; x: number; z: number; rotation: number; scale?: number }[]
const roomPresets: Partial<Record<LumaRoomStyle, RoomPreset>> = {
  'habitat-conservatory': conservatoryRoom as RoomPreset,
  'habitat-coastal-lab': coastalLabRoom as RoomPreset,
  'habitat-air-lab': windwardAirRoom as RoomPreset,
  'habitat-seed-lab': seedLabRoom as RoomPreset,
  'habitat-maintenance': [
    { asset: 'luma/rotor-balancing-cell', x: -.60, z: -.09, rotation: 0 },
    { asset: 'luma/rotor-wash-cabinet', x: 2.64, z: -2.81, rotation: 0 },
    { asset: 'luma/acoustic-workshop-screen', x: -3.52, z: -2.30, rotation: 1 },
    { asset: 'luma/drone-component-wall', x: -.35, z: -3.65, rotation: 0 },
    { asset: 'luma/drone-service-trolley', x: 2.9, z: .00, rotation: 0 },
    { asset: 'luma/waiting-bench', x: 3.25, z: 3.0, rotation: 1 },
    { asset: 'luma/planter', x: -3.46, z: 3.3, rotation: 0 },
  ],
}

function furnishingSize(asset: RoomFurnishingAsset) {
  const fixture = roomFurnishingCatalog[asset]
  return { width: Math.max(fixture.width, 'depth' in fixture ? fixture.depth : 0), height: fixture.height }
}

export function lumaRoomLayout(style: LumaRoomStyle, people: number) {
  const parts: LumaRoomPart[] = []
  const place = (asset: LumaAssetId, x: number, z: number, width: number, height: number,
    rotation = 0, y = .19) => parts.push({ asset, x, z, width, height, rotation, y })
  place('luma/floor-deck', 0, 0, 10, .19, 0, 0)
  place('luma/panoramic-wall', 0, -4.6, 9.4, 3.05)
  const custom = roomPresets[style]
  if (custom) {
    for (const { asset, x, z, rotation, scale = 1 } of custom) {
      const { width, height } = furnishingSize(asset)
      place(asset, x, z, width * scale, height * scale, rotation * Math.PI / 2)
    }
    return parts
  }
  if (style === 'habitat-airframe') {
    const furnish = (asset: keyof typeof roomFurnishingCatalog, x: number, z: number, rotation = 0) => {
      const { width, height } = roomFurnishingCatalog[asset]
      place(asset, x, z, width, height, rotation)
    }
    for (const x of [-2.16, 2.16]) {
      furnish('luma/drone-inspection-bench', x, -.72)
      furnish('luma/drone-component-wall', x, -3.59)
    }
    furnish('luma/drone-service-trolley', .03, -2.51)
    furnish('luma/planter', -3.60, 3.56, -.24)
    furnish('luma/waiting-bench', 3.45, 3.58, Math.PI / 2)
    return parts
  }
  if (style === 'habitat-grow' || style === 'habitat-logistics' || style === 'habitat-optics') {
    const { station, rack, height, wallHeight } = specialty[style]
    for (const x of [-2.35, 2.35]) {
      place(station, x, -.38, 2.37, height)
      place(rack, x, -3.48, 3.06, wallHeight)
    }
    place('luma/service-cart', 0, -2.06, 1.14, .96)
    place('luma/planter', -3.26, 3.66, 1.60, 1.14)
    place('luma/waiting-bench', 3.23, 3.73, 2.06, 1.01)
    return parts
  }
  if (style === 'habitat-review') {
    place('luma/review-table', 0, -.55, 4.12, 1.35)
    const seats = Math.min(8, Math.max(3, people))
    for (let i = 0; i < seats; i++) {
      const angle = i / seats * 2 * Math.PI
      place('luma/task-chair', Math.sin(angle) * 2.82, Math.cos(angle) * 2.82 - .55, .96, 1.52, angle + Math.PI)
    }
    place('luma/waiting-bench', -3.77, 2.8, 2.25, 1.10, Math.PI / 2)
    place('luma/planter', 3.55, 2.87, 1.96, 1.19, -Math.PI / 6)
    return parts
  }
  for (const x of [-2, 2]) {
    const instrument = style === 'habitat-lab' && x > 0
    place(instrument ? 'luma/instrument-bench' : 'luma/workstation', x, -1.15, 3.45, instrument ? 1.86 : 2.30)
    place('luma/task-chair', x, .53, .96, 1.52, Math.PI)
  }
  const console = style === 'habitat-lab' ? 'luma/spectral-console' : 'luma/standing-console'
  place(console, -3.48, 2.65, 2.02, 1.79, Math.PI / 2)
  place(console, 3.48, 2.65, 2.02, 1.79, -Math.PI / 2)
  place('luma/service-cabinet', -3.52, -3.38, 1.48, 1.82)
  place('luma/service-cart', .12, -3.36, 1.42, 1.16)
  place('luma/planter', 3.41, 4.08, 1.84, 1.14, -Math.PI / 12)
  return parts
}

type RoomPart = LumaRoomPart & { furnishingId?: string }
const structure = new Set<LumaAssetId>(['luma/floor-deck', 'luma/panoramic-wall'])

export function roomLayoutForPlace(node: SocietyNode, people: number, distant = false): RoomPart[] {
  if (distant) return [{ asset: 'luma/floor-deck', x: 0, z: 0, width: 10, height: .19, rotation: 0, y: 0 }]
  const style = lumaRoomForPlace(node.appearance) ?? (node.kind === 'council' ? 'habitat-review' : node.kind === 'department' ? 'habitat-lab' : 'habitat')
  const preset = lumaRoomLayout(style, people)
  const saved = furnishingsOnFloor(node)
  if (!saved) return preset
  const room = saved.includePreset ? preset : preset.filter(part => structure.has(part.asset))
  return [...room, ...saved.items.map(item => {
    const { width, height } = furnishingSize(item.asset)
    return {
      asset: item.asset, x: item.x, z: item.z, width: width * item.scale, height: height * item.scale,
      rotation: item.rotation * Math.PI / 2, y: .19, furnishingId: item.id,
    }
  })]
}
