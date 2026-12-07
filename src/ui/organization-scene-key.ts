import type { SocietyNode } from '../shared/society.js'
import { nodePosition } from './organization-map-layout.js'
import { furnishingsOnFloor } from '../shared/society.js'

/** The scene reads these visual fields only. Institutional instructions, model
 * connections, budgets and rules must not recreate its GPU resources.
 * Order and effective positions matter because unsaved layouts use grid slots.
 */
export function organizationSceneKey(nodes: SocietyNode[], heights: ReadonlyMap<string, number>, contents: ReadonlyMap<string, SocietyNode[]>,
  links: readonly { from: string; to: string; kind: string }[], options: { scopeId?: string; interior: boolean; landscape: string }) {
  const appearance = (node: SocietyNode) => {
    const value = node.appearance
    return [value?.asset, value?.character, value?.skinTone, value?.layout, value?.landscape, value?.roomStyle, value?.rotation ?? 0,
      options.interior ? furnishingsOnFloor(node) : [value?.facadeModules, value?.facadeFinish]]
  }
  return JSON.stringify([
    options.scopeId ?? nodes[0]?.parentId ?? 'empty', options.interior, options.landscape,
    nodes.map((node, index) => {
      const children = node.kind === 'agent' ? [] : contents.get(node.id) ?? []
      const district = !options.interior && (node.kind === 'community' || node.appearance?.layout === 'district' && !node.appearance.asset)
      const roomStyle = node.appearance?.roomStyle ?? (node.kind === 'council' ? 'meeting' : 'other')
      const meeting = options.interior && (roomStyle === 'meeting' || roomStyle === 'habitat-review')
      const places = district ? children.filter(child => child.kind !== 'agent') : [], shown = places.slice(0, 16)
      return [node.id, node.name, node.kind, nodePosition(node, index, nodes.length), appearance(node), node.agent?.role, heights.get(node.id) ?? 7,
        meeting ? Math.min(8, Math.max(3, children.filter(child => child.kind === 'agent').length)) : 0, places.length,
        shown.map((child, slot) => [child.id, child.kind, nodePosition(child, slot, shown.length), child.appearance?.asset, child.appearance?.facadeModules,
          child.appearance?.facadeFinish, child.appearance?.rotation ?? 0, heights.get(child.id) ?? 7])]
    }),
    links.map(link => [link.from, link.to, link.kind]),
  ])
}
