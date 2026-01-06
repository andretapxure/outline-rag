import type { Citation } from '../types'

export default function Citations({ citations }: { citations: Citation[] }) {
  if (!citations?.length) return null
  return (
    <ol className="list-decimal ml-6 space-y-1">
      {citations.map(c => (
        <li key={c.idx}>
          <a className="text-blue-600 hover:underline" href={c.url} target="_blank" rel="noreferrer">
            [{c.idx}] {c.title}
          </a>
          {c.heading_path ? <span className="text-gray-500"> — {c.heading_path}</span> : null}
        </li>
      ))}
    </ol>
  )
}


