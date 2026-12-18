// Store blobs alongside local metadata so playback works after a reload.
function transact(mode, operation) {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open('andaaz-cookbook', 1)
    request.onupgradeneeded = () => request.result.createObjectStore('entries', { keyPath: 'recipe.recipe_id' })
    request.onerror = () => reject(request.error)
    request.onsuccess = () => {
      const db = request.result
      const transaction = db.transaction('entries', mode)
      const result = operation(transaction.objectStore('entries'))
      transaction.oncomplete = () => resolve(result.result)
      transaction.onabort = () => reject(transaction.error)
      db.close()
    }
  })
}

export const listLocal = () => transact('readonly', store => store.getAll())
export const saveLocal = entry => transact('readwrite', store => store.put(entry))
export const removeLocal = id => transact('readwrite', store => store.delete(id))
