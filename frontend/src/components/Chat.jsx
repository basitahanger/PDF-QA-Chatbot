import { useEffect, useRef, useState } from 'react'
import { askQuestion, errorMessage } from '../services/api.js'

const SUGGESTIONS = ['What is ', 'What are the features of ', 'What are the applications of ']

export default function Chat({ doc, onExpired }) {
  const [messages, setMessages] = useState([{
    from: 'bot',
    text: doc ? `${doc.filename} is ready. Ask using words that are likely to appear in it.`
      : 'Hello! Upload a PDF to start asking questions.',
  }])
  const [question, setQuestion] = useState('')
  const [loading, setLoading] = useState(false)
  const input = useRef(null)
  const log = useRef(null)

  useEffect(() => { log.current.scrollTop = log.current.scrollHeight }, [messages, loading])

  const add = (message) => setMessages((old) => [...old, message])

  async function send() {
    const text = question.trim()
    if (loading) return
    if (!text) return add({ from: 'bot', text: 'Please enter a question.', error: true })
    add({ from: 'user', text })
    setQuestion('')
    setLoading(true)
    try {
      const { answer, page } = await askQuestion(doc.document_id, text)
      add({ from: 'bot', text: answer, page })
    } catch (err) {
      if (err.response?.status === 404) return onExpired(errorMessage(err))
      add({ from: 'bot', text: errorMessage(err), error: true })
      setQuestion(text) // let the user retry
    } finally {
      setLoading(false)
    }
  }

  function onKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
      e.preventDefault()
      send()
    }
  }

  return (
    <section className="chat">
      <div className="log" ref={log} aria-live="polite">
        {messages.map((m, i) => (
          <div key={i} className={`message ${m.from} ${m.error ? 'error' : ''} ${m.page ? 'passage' : ''}`}>
            {m.page && <span className="page">Page {m.page}</span>}
            <p>{m.text}</p>
          </div>
        ))}
        {loading && <div className="message bot muted">Searching the document…</div>}
      </div>
      <div className="suggestions">
        {SUGGESTIONS.map((s) => (
          <button key={s} disabled={!doc} onClick={() => { setQuestion(s); input.current.focus() }}>{s.trim()}…</button>
        ))}
      </div>
      <div className="composer">
        <textarea ref={input} rows="2" maxLength="500" value={question} disabled={!doc}
          aria-label="Your question"
          placeholder={doc ? 'Ask a question (Shift + Enter for a new line)' : 'Upload a PDF first'}
          onChange={(e) => setQuestion(e.target.value)} onKeyDown={onKeyDown} />
        <button className="primary" onClick={send} disabled={!doc || loading}>Send</button>
      </div>
    </section>
  )
}
