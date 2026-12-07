import { z } from 'zod'
import { identifier } from './identifier.js'
import { generatedDesign,generatedObjectPlacement } from './generated-design.js'
import type { GeneratedDesign,GeneratedObject } from './generated-design.js'

export const generatedDesignEntry = z.strictObject({ id:identifier,design:generatedDesign })
export const referencedGeneratedObject = generatedObjectPlacement.extend({ designId:identifier })
export type GeneratedDesignEntry = z.infer<typeof generatedDesignEntry>
export type ReferencedGeneratedObject = z.infer<typeof referencedGeneratedObject>

export function generatedDesignRegistry(entries:readonly GeneratedDesignEntry[]) {
  const registry = new Map(entries.map(({ id,design })=>[id,design]))
  if (registry.size!==entries.length) throw new Error('Give each shared design a unique ID.')
  return registry
}

export function resolveGeneratedObject({ designId,...placement }:ReferencedGeneratedObject,registry:ReadonlyMap<string,GeneratedDesign>):GeneratedObject {
  const design = registry.get(designId)
  if (!design) throw new Error(`The placement ${placement.id} refers to a missing design ${designId}.`)
  return { ...placement,design }
}
