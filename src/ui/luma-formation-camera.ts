import type { SurveyDronePose, SurveyFormation } from './luma-survey-fleet.js'

export type FormationPerspective = 'formation' | 'lead'
export type FormationView = { formation: SurveyFormation; perspective: FormationPerspective }

export function formationCameraFrame(poses: readonly SurveyDronePose[], perspective: FormationPerspective, heading: number, aspect: number, fov: number) {
  const lead = poses[0]
  if (!lead) return
  let x = lead.x, y = lead.y, z = lead.z, radius = 1.47
  if (perspective === 'formation') {
    let left = x, right = x, floor = y, ceiling = y, back = z, front = z
    for (const pose of poses) {
      left = Math.min(left, pose.x); right = Math.max(right, pose.x)
      floor = Math.min(floor, pose.y); ceiling = Math.max(ceiling, pose.y)
      back = Math.min(back, pose.z); front = Math.max(front, pose.z)
    }
    x = (left + right) / 2; y = (floor + ceiling) / 2; z = (back + front) / 2
    for (const pose of poses) radius = Math.max(radius, Math.hypot(pose.x - x, pose.y - y, pose.z - z) + 1.47)
  }
  const vertical = fov * Math.PI / 360
  const limitingAngle = Math.min(vertical, Math.atan(Math.tan(vertical) * Math.max(.3, aspect)))
  const distance = Math.max(5.1, radius * 1.13 / Math.sin(limitingAngle))
  const pitch = perspective === 'lead' ? .40 : .61
  const azimuth = perspective === 'lead' ? lead.yaw + .81 : heading + .62
  const span = distance * Math.cos(pitch)
  return {
    target: [x, y, z] as const,
    position: [x + span * Math.sin(azimuth), y + distance * Math.sin(pitch), z + span * Math.cos(azimuth)] as const,
  }
}
