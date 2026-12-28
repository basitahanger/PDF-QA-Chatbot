import { useState } from 'react'
import { errorMessage, uploadPdf } from '../services/api.js'

const MAX_BYTES = 10 * 1024 * 1024
const size = (bytes) => bytes < 1048576 ? `${Math.ceil(bytes / 1024)} KB` : `${(bytes / 1048576).toFixed(1)} MB`

export default function Upload({ onReady }) {
  const [file, setFile] = useState(null)
  const [progress, setProgress] = useState(0)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [dragging, setDragging] = useState(false)

  async function handle(chosen) {
    if (!chosen || busy) return
    setFile(chosen)
    setError('')
    if (!chosen.name.toLowerCase().endsWith('.pdf')) return setError('Only PDF files are accepted.')
    if (chosen.size > MAX_BYTES) return setError('The PDF is larger than 10 MB.')
    setBusy(true)
    setProgress(0)
    try {
      onReady(await uploadPdf(chosen, setProgress))
    } catch (err) {
      setError(errorMessage(err))
      setBusy(false)
    }
  }

  return (
    <section>
      <label
        className={`dropzone ${dragging ? 'dragging' : ''}`}
        onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => { e.preventDefault(); setDragging(false); handle(e.dataTransfer.files[0]) }}
      >
        <input type="file" accept=".pdf,application/pdf" className="sr" disabled={busy}
          onChange={(e) => { handle(e.target.files[0]); e.target.value = '' }} />
        <strong>Drop your PDF here or browse files</strong>
        <span className="muted">PDF only, up to 10 MB</span>
        {file && <span className="filename">{file.name} ({size(file.size)})</span>}
        {busy && (
          <>
            <progress max="100" value={progress < 100 ? progress : undefined} />
            <span role="status">{progress < 100 ? `Uploading ${progress}%` : 'Reading and indexing pages…'}</span>
          </>
        )}
      </label>
      {error && <p className="error" role="alert">{error}</p>}
    </section>
  )
}
