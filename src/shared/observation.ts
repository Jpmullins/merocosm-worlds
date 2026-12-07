export type ObservedAgent = {
  id: string
  name: string
  group: string
  state: string
  kind?: 'worker' | 'verifier'
}
