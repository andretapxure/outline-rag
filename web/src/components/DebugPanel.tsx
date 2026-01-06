import type { QueryDebugEntry } from '../types'

export default function DebugPanel({ debug }: { debug: { retrieved_top: QueryDebugEntry[], reranked_top: QueryDebugEntry[] } }) {
  return (
    <div className="overflow-x-auto text-sm">
      <div className="mb-3">
        <h4 className="font-medium mb-1">Retrieved (top)</h4>
        <table className="min-w-full border">
          <thead className="bg-gray-100">
            <tr>
              <th className="p-1 border">chunk_id</th>
              <th className="p-1 border">score</th>
              <th className="p-1 border">doc_id</th>
              <th className="p-1 border">title</th>
            </tr>
          </thead>
          <tbody>
            {debug.retrieved_top.map((r) => (
              <tr key={r.chunk_id}>
                <td className="p-1 border">{r.chunk_id}</td>
                <td className="p-1 border">{r.score.toFixed(4)}</td>
                <td className="p-1 border">{r.metadata?.doc_id}</td>
                <td className="p-1 border">{r.metadata?.title}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div>
        <h4 className="font-medium mb-1">Reranked (top)</h4>
        <table className="min-w-full border">
          <thead className="bg-gray-100">
            <tr>
              <th className="p-1 border">chunk_id</th>
              <th className="p-1 border">sim</th>
              <th className="p-1 border">rerank</th>
              <th className="p-1 border">doc_id</th>
              <th className="p-1 border">title</th>
            </tr>
          </thead>
          <tbody>
            {debug.reranked_top.map((r) => (
              <tr key={r.chunk_id}>
                <td className="p-1 border">{r.chunk_id}</td>
                <td className="p-1 border">{r.score.toFixed(4)}</td>
                <td className="p-1 border">{(r.rerank_score ?? 0).toFixed(4)}</td>
                <td className="p-1 border">{r.metadata?.doc_id}</td>
                <td className="p-1 border">{r.metadata?.title}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}


