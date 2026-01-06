import re
from typing import Tuple
from app.utils.hashing import sha1_of_text


_multi_blank_re = re.compile(r"\n{3,}")
_trailing_ws_re = re.compile(r"[ \t]+\n")


def normalize_markdown(md: str) -> Tuple[str, str]:
	# Preserve links and images; remove extra blank lines and trailing spaces
	text = _trailing_ws_re.sub("\n", md)
	text = _multi_blank_re.sub("\n\n", text)
	# Do not alter code blocks or HTML, just return as-is with basic cleanup
	content_hash = sha1_of_text(text)
	return text, content_hash


