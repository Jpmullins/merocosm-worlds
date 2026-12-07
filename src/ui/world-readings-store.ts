import { useSyncExternalStore } from 'react'
import { emptyWorldReadings,readingValue } from '../shared/world-readings.js'
import type { ReadingObject,ReadWorldSignal,WorldReadings } from '../shared/world-readings.js'

export function makeWorldReadingsStore() {
  let snapshot = emptyWorldReadings
  const listeners = new Set<()=>void>()
  return {
    getSnapshot:()=>snapshot,
    get observed() { return listeners.size>0 },
    subscribe(listener:()=>void) {
      listeners.add(listener)
      return ()=>{ listeners.delete(listener) }
    },
    publish(next:WorldReadings) {
      if (next===snapshot || next.size===snapshot.size && [...next].every(([key,value])=>snapshot.get(key)===value)) return
      snapshot=next
      for (const listener of listeners) listener()
    },
  }
}

export type WorldReadingsStore = ReturnType<typeof makeWorldReadingsStore>
export type ArtifactReadings = { store:WorldReadingsStore;owner?:ReadingObject }

const noSubscription = ()=>()=>undefined
const emptySnapshot = ()=>emptyWorldReadings
export function useArtifactSignals(readings?:ArtifactReadings,observe=true):ReadWorldSignal {
  const store = observe ? readings?.store : undefined
  const snapshot = useSyncExternalStore(store?.subscribe??noSubscription,store?.getSnapshot??emptySnapshot,emptySnapshot)
  return source=>readingValue(snapshot,source,readings?.owner)
}
