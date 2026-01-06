## outline-rag

Monorepo para um RAG (Retrieval-Augmented Generation) de alta qualidade baseado em conteúdo do Outline Cloud, com backend FastAPI e frontend React (Vite). Pronto para rodar em ambiente cloud via Docker Compose.

### Stack
- Backend: Python 3.11, FastAPI, Uvicorn, Postgres 16 + pgvector, SQLAlchemy 2, Alembic, LlamaIndex + Postgres vector store, sentence-transformers (cross-encoder para rerank), httpx + tenacity, pydantic-settings, python-dotenv, structlog.
- Frontend: React + Vite + TypeScript, TailwindCSS, react-markdown (seguro).

### Fonte
- Outline Cloud da Zener Digital: `https://zenerdigital.getoutline.com`
- Autenticação via API Key (Bearer).

### Como rodar (Docker Compose)
1) Copie `env.example` para `.env` e ajuste variáveis (especialmente OUTLINE_API_KEY).
2) Copie `web/env.example` para `web/.env` e ajuste `VITE_API_BASE_URL`.
3) Suba com:

```bash
docker compose up --build
```

Serviços:
- DB (Postgres + pgvector): porta 5432
- API (FastAPI): porta 8000
- Web (Nginx servindo build Vite): porta 3000

### Sincronização com Outline
- Endpoint de teste de credencial: `probe_auth()` (ajustável se Outline mudar).
- Endpoints de listagem/consulta centralizados em `app/outline/client.py`, com retries e paginação.
- Modos:
  - Full: baixa tudo e reindexa.
  - Incremental: busca por `updated_at` desde `sync_state`.

### Endpoints
- `GET /health`
- `POST /sync` body opcional: `{ "full": boolean }`
- `POST /query` body: `{ "question": string, "debug"?: boolean }`

Exemplos `curl`:
```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/sync -H "Content-Type: application/json" -d '{}'
curl -X POST http://localhost:8000/query -H "Content-Type: application/json" -d '{"question":"O que é X?","debug":true}'
```

### Configuração de Ambiente
Veja `.env.example` e `web/.env.example`. Principais variáveis:
- OUTLINE_BASE_URL, OUTLINE_API_KEY
- DATABASE_URL (ex.: postgresql+psycopg://postgres:postgres@postgres:5432/outline_rag)
- ALLOWED_ORIGINS (ex.: http://localhost:5173,http://localhost:3000)

### Observações sobre Outline API
- Este repositório usa endpoints padrão documentados do Outline (ex.: `/api/collections.list`, `/api/documents.list`, `/api/documents.info`).
- Caso sua instância utilize endpoints diferentes/versões, ajuste em `app/outline/client.py`.
- `probe_auth()` tenta uma chamada simples que deve retornar 200 para validar token.

### Desenvolvimento
- Backend:
  - Rodar migrações: `alembic upgrade head`
  - Rodar API local: `uvicorn app.main:app --reload`
- Frontend:
  - `cd web`
  - `npm install`
  - `npm run dev`

### Testes
- `pytest`
- Inclui testes de chunking e normalização.

### Segurança
- Não há controle de acesso interno (conforme requisito).
- Não expõe secrets no modo debug.


