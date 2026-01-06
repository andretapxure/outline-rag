import { useState } from 'react'

export default function MessageInput({ disabled, onSend }: { disabled?: boolean, onSend: (text: string) => void }) {
  const [value, setValue] = useState('')

  const submit = () => {
    const text = value.trim()
    if (!text) return
    onSend(text)
    setValue('')
  }

  return (
    <div className="flex items-end gap-2">
      <textarea
        className="flex-1 border rounded p-2 min-h-[60px]"
        placeholder="Faça sua pergunta... (Enter para enviar, Shift+Enter nova linha)"
        value={value}
        onChange={e => setValue(e.target.value)}
        disabled={disabled}
        onKeyDown={(e) => {
          if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault()
            submit()
          }
        }}
      />
      <button onClick={submit} disabled={disabled} className="px-3 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50">Enviar</button>
    </div>
  )
}


