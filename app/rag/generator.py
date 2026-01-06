from typing import List, Dict, Any
import structlog
from app.settings import settings

log = structlog.get_logger()


def _build_prompt_pt(question: str, contexts: List[Dict[str, Any]]) -> str:
	# Build a grounded, step-by-step instruction prompt in PT-BR
	source_items = []
	for i, c in enumerate(contexts, start=1):
		meta = c.get("metadata", {})
		title = meta.get("title") or "Documento"
		heading = meta.get("heading_path")
		source_items.append(f"[{i}] {title}" + (f" — {heading}" if heading else ""))
	sources_header = "Fontes:\n" + "\n".join(source_items)

	context_texts = "\n\n".join([f"[{i+1}] {c['text']}" for i, c in enumerate(contexts)])
	instructions = (
		"Você é um assistente técnico. Com base apenas nas fontes abaixo, explique passo a passo, "
		"em português claro, como atender ao pedido do usuário. Seja preciso e não invente nada "
		"que não esteja nas fontes. Se faltar informação essencial, diga explicitamente o que falta.\n\n"
		"Formato de resposta:\n"
		"- Passo a passo numerado ou seções claras.\n"
		"- Inclua referências no texto usando [1], [2], etc. quando cada passo vier de uma fonte.\n"
		"- Evite citar trechos longos; prefira explicar com suas palavras mantendo fidelidade às fontes.\n"
	)
	return f"{instructions}\nPergunta: {question}\n\n{sources_header}\n\nTrechos:\n{context_texts}\n"


def generate_explanation_pt(question: str, contexts: List[Dict[str, Any]]) -> str:
	# Prefer OpenAI if configured
	if settings.openai_api_key and settings.answer_mode == "generative":
		try:
			from openai import OpenAI
			client = OpenAI(api_key=settings.openai_api_key)
			prompt = _build_prompt_pt(question, contexts)
			resp = client.chat.completions.create(
				model=settings.openai_model,
				messages=[
					{"role": "system", "content": "Responda sempre em português do Brasil."},
					{"role": "user", "content": prompt},
				],
				temperature=0.2,
				max_tokens=800,
			)
			return resp.choices[0].message.content or ""
		except Exception as e:
			log.warning("openai_generation_failed", error=str(e))
	# Fallback: concise extractive guide stitched together
	steps: List[str] = []
	for i, c in enumerate(contexts[:6], start=1):
		txt = c["text"].strip()
		if len(txt) > 400:
			txt = txt[:400].rsplit(" ", 1)[0] + "..."
		steps.append(f"{i}. {txt} [{i}]")
	return "Síntese orientada (modo básico):\n" + "\n".join(steps)


