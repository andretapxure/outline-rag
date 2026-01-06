from typing import List, Tuple, Optional
import re
from app.utils.hashing import sha1_of_text


HEADING_RE = re.compile(r"^(#{1,3})[ \t]+(.+)$", re.MULTILINE)
CODE_FENCE_RE = re.compile(r"^```.*$", re.MULTILINE)


def _find_code_fence_positions(text: str) -> List[Tuple[int, int]]:
	positions: List[Tuple[int, int]] = []
	stack: List[int] = []
	for match in CODE_FENCE_RE.finditer(text):
		idx = match.start()
		if stack:
			start = stack.pop()
			positions.append((start, idx))
		else:
			stack.append(idx)
	return positions


def _in_code_block(pos: int, code_blocks: List[Tuple[int, int]]) -> bool:
	for s, e in code_blocks:
		if s <= pos <= e:
			return True
	return False


def _split_by_headings(md: str) -> List[Tuple[str, str]]:
	# Returns list of (heading_path, section_text)
	code_blocks = _find_code_fence_positions(md)
	sections: List[Tuple[str, str]] = []
	last_pos = 0
	current_path: List[str] = []
	for m in HEADING_RE.finditer(md):
		if _in_code_block(m.start(), code_blocks):
			continue
		level = len(m.group(1))
		title = m.group(2).strip()
		# Close previous section
		if sections or last_pos == 0:
			if m.start() > last_pos:
				text = md[last_pos : m.start()].strip()
				if text:
					sections.append(("/".join(current_path), text))
		# Update heading path
		if level == 1:
			current_path = [title]
		elif level == 2:
			current_path = current_path[:1] + [title]
		else:
			current_path = current_path[:2] + [title]
		last_pos = m.end()
	# tail
	tail = md[last_pos:].strip()
	if tail:
		sections.append(("/".join(current_path), tail))
	return sections


def _split_by_size(md: str, target_chars: int, overlap_chars: int) -> List[Tuple[str, str]]:
	# Heading path empty
	chunks: List[Tuple[str, str]] = []
	n = len(md)
	start = 0
	while start < n:
		end = min(n, start + target_chars)
		# Avoid cutting through code fence lines if possible
		slice_ = md[start:end]
		last_fence = slice_.rfind("\n```")
		if last_fence > 0:
			end = start + last_fence
			slice_ = md[start:end]
		chunks.append(("", slice_.strip()))
		if end == n:
			break
		start = max(0, end - overlap_chars)
	return chunks


def chunk_markdown(
	doc_id: str,
	title: str,
	url: Optional[str],
	md: str,
	target_chars: int = 2800,
	overlap_chars: int = 400,
) -> List[dict]:
	sections = _split_by_headings(md)
	if not sections:
		sections = _split_by_size(md, target_chars=target_chars, overlap_chars=overlap_chars)

	chunks: List[dict] = []
	offset = 0
	for idx, (heading_path, text) in enumerate(sections):
		if not text:
			continue
		start_offset = md.find(text, offset)
		if start_offset == -1:
			start_offset = offset
		end_offset = start_offset + len(text)
		offset = end_offset
		chunk_id = f"{doc_id}:{idx:04d}"
		chunks.append(
			{
				"chunk_id": chunk_id,
				"doc_id": doc_id,
				"title": title,
				"url": url,
				"heading_path": heading_path or None,
				"text": text,
				"start_offset": start_offset,
				"end_offset": end_offset,
				"content_hash": sha1_of_text(text),
			}
		)
	return chunks


