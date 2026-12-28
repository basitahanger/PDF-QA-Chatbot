import { useEffect, useState } from 'react'
import Upload from './components/Upload.jsx'
import Chat from './components/Chat.jsx'
import { checkHealth, clearDocument } from './services/api.js'

export default function App() {
  const [doc, setDoc] = useState(null) // details of the processed PDF
  const [online, setOnline] = useState(null)
  const [notice, setNotice] = useState('')

  // Check the backend now, then every 5 seconds
  useEffect(() => {
    const check = () => checkHealth().then(() => setOnline(true), () => setOnline(false))
    check()
    const timer = setInterval(check, 5000)
    return () => clearInterval(timer)
  }, [])

  function newDocument() {
    clearDocument(doc.document_id).catch(() => {}) // fine if already gone
    setDoc(null)
  }

  function sessionExpired(message) {
    setDoc(null)
    setNotice(message)
  }

  return (
    <div className="layout">
      <aside>
        <div className="brand"><span className="logo">Q</span> PDF QA Chatbot</div>
        <p className="muted">Upload a PDF, ask a question, and get the closest matching passage with its page number.</p>
        <button className="primary" onClick={newDocument} disabled={!doc}>New document</button>
        <section className="doc">
          <h2>Current document</h2>
          {doc ? (
            <>
              <p className="filename">{doc.filename}</p>
              <dl>
                <dt>Pages</dt><dd>{doc.pages}</dd>
                <dt>Text chunks</dt><dd>{doc.chunks}</dd>
                <dt>Status</dt><dd className="ready">Ready</dd>
              </dl>
            </>
          ) : <p className="muted">No PDF uploaded yet.</p>}
        </section>
      </aside>

      <main>
        <header>
          <div>
            <h1>Your documents, understood.</h1>
            <p className="muted">Answers are passages quoted from your PDF, not AI-written text.</p>
          </div>
          <span className={`status ${online ? 'on' : online === false ? 'off' : ''}`} role="status">
            {online ? 'Backend connected' : online === false ? 'Backend unavailable' : 'Connecting…'}
          </span>
        </header>
        {!doc && notice && <p className="error" role="alert">{notice}</p>}
        {!doc && <Upload onReady={(data) => { setNotice(''); setDoc(data) }} />}
        {/* A new key gives every document a fresh conversation */}
        <Chat key={doc?.document_id || 'empty'} doc={doc} onExpired={sessionExpired} />
      </main>
    </div>
  )
}
