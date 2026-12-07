export function download(name: string, content: BlobPart, type: string) {
  const url = URL.createObjectURL(new Blob([content], { type }))
  const link = document.createElement('a')
  link.href = url
  link.download = name.replace(/[^a-zA-Z0-9._-]+/g, '-').toLowerCase()
  link.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}
