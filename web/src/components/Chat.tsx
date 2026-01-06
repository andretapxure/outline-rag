import { useState, useMemo, useRef, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import { postQuery } from '../lib/api'
import MessageList from './MessageList'
import MessageInput from './MessageInput'
import Citations from './Citations'
import DebugPanel from './DebugPanel'
import type { Citation, QueryResponse } from '../types'

type Message = {
  id: string
  role: 'user' | 'assistant'
  content: string
  citations?: Citation[]
  debug?: QueryResponse['debug']
}

export default function Chat() {
  const [messages, setMessages] = useState<Message[]>([])
  const [pending, setPending] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [debug, setDebug] = useState(false)
  const listRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages])

  const onSend = async (text: string) => {
    setError(null)
    const userMsg: Message = { id: crypto.randomUUID(), role: 'user', content: text }
    setMessages(prev => [...prev, userMsg])
    setPending(true)
    try {
      const res = await postQuery(text, debug)
      const assistantMsg: Message = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: res.answer,
        citations: res.citations,
        debug: res.debug
      }
      setMessages(prev => [...prev, assistantMsg])
    } catch (e: any) {
      setError(e.message || 'Erro ao consultar a API')
    } finally {
      setPending(false)
    }
  }

  const onClear = () => {
    setMessages([])
    setError(null)
  }

  return (
    <div className="flex flex-col gap-3">
      <div className="flex items-center gap-3">
        <button onClick={onClear} className="px-3 py-1.5 rounded border text-sm bg-white hover:bg-gray-50">Clear chat</button>
        <label className="inline-flex items-center gap-2 text-sm">
          <input type="checkbox" checked={debug} onChange={() => setDebug(v => !v)} />
          Debug
        </label>
        {pending && <span className="text-sm text-gray-500">Carregando...</span>}
        {error && <span className="text-sm text-red-600">{error}</span>}
      </div>

      <div ref={listRef} className="border rounded bg-white h-[60vh] overflow-auto">
        <MessageList messages={messages} />
      </div>

      <MessageInput disabled={pending} onSend={onSend} />

      {messages.filter(m => m.role === 'assistant' && m.citations?.length).slice(-1).map(m => (
        <div key={m.id} className="border rounded bg-white p-3">
          <h3 className="font-medium mb-2">Fontes</h3>
          <Citations citations={m.citations!} />
          {debug && m.debug && (
            <>
              <h3 className="font-medium mt-3 mb-2">Debug</h3>
              <DebugPanel debug={m.debug} />
            </>
          )}
        </div>
      ))}
    </div>
  )
}


