import { z } from 'zod'
import { generatedAssembly, artifactStand } from './generated-design.js'
import type { GeneratedAssembly, GeneratedObject } from './generated-design.js'
import { worldArtifact } from './world-artifact.js'
import type { WorldArtifact } from './world-artifact.js'

export const worldFileByteLimit = 512 * 1024
const artifactFormat = 'merocosm.world-artifact.v1'
const objectFormat = 'merocosm.world-object.v1'
const worldFile = z.discriminatedUnion('format', [
  z.strictObject({ format:z.literal(artifactFormat), artifact:worldArtifact }),
  z.strictObject({ format:z.literal(objectFormat), object:generatedAssembly }),
])

export function writeWorldArtifact(artifact:WorldArtifact) {
  return JSON.stringify({ format:artifactFormat,artifact },null,2)+'\n'
}

export function writeWorldObject({ design,artifact,motionInputs,rotation,elevation,terrainAnchor,route }:GeneratedObject) {
  return JSON.stringify({ format:objectFormat,object:{ design,artifact,motionInputs,rotation,elevation,terrainAnchor,route } },null,2)+'\n'
}

export function readWorldObject(source:string):GeneratedAssembly {
  let json:unknown
  try { json = JSON.parse(source) }
  catch { throw new Error('Choose a readable Merocosm JSON file.') }
  const result = worldFile.safeParse(json)
  if (!result.success) {
    const issue = result.error.issues[0]
    const path = issue?.path.join('.')
    throw new Error(path === 'format' ? 'Choose an Merocosm world artifact or world object export.' :
      path ? `${path} — ${issue.message}` : issue?.message ?? 'Review the world file.')
  }
  return result.data.format === objectFormat ? result.data.object : artifactStand(result.data.artifact)
}
