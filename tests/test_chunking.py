from app.rag.chunking import chunk_markdown


def test_chunk_by_headings():
	md = """# Título

Intro

## Seção A
Texto A

### Sub A1
Texto A1

## Seção B
Texto B
"""
	chunks = chunk_markdown(doc_id="d1", title="Doc", url=None, md=md, target_chars=1000, overlap_chars=100)
	heads = [c["heading_path"] for c in chunks]
	assert any(h == "Título/Seção A/Sub A1" for h in heads)
	assert any(h == "Título/Seção B" for h in heads)


def test_chunk_fallback_size_and_overlap():
	md = ("linha " * 2000).strip()
	chunks = chunk_markdown(doc_id="d2", title="Doc", url=None, md=md, target_chars=500, overlap_chars=100)
	assert len(chunks) >= 3
	# overlap approximately
	assert chunks[1]["start_offset"] < chunks[0]["end_offset"]


