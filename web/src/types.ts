export type Citation = {
  idx: number
  title: string
  url?: string
  doc_id?: string
  chunk_id?: string
  heading_path?: string
}

export type QueryDebugEntry = {
  chunk_id: string
  score: number
  rerank_score?: number
  metadata: Record<string, any>
}

export type QueryResponse = {
  answer: string
  citations: Citation[]
  debug?: {
    retrieved_top: QueryDebugEntry[]
    reranked_top: QueryDebugEntry[]
  }
}


