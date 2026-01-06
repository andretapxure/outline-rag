import { useState } from 'react'
import Chat from './components/Chat'

export default function App() {
  return (
    <div className="min-h-screen flex flex-col bg-gray-50">
      <header className="border-b bg-white">
        <div className="max-w-5xl mx-auto px-4 py-3 flex items-center justify-between">
          <h1 className="text-lg font-semibold">Outline RAG Chat</h1>
          <a className="text-sm text-blue-600 hover:underline" href="https://zenerdigital.getoutline.com" target="_blank" rel="noreferrer">Outline</a>
        </div>
      </header>
      <main className="flex-1">
        <div className="max-w-5xl mx-auto px-4 py-4">
          <Chat />
        </div>
      </main>
    </div>
  )
}


