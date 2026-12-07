import { z } from 'zod'
export const identifier = z.string().min(1).max(96).regex(/^[a-z0-9][a-z0-9._-]*$/)
