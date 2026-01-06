def safe_truncate_words(s: str, max_len: int) -> str:
	if len(s) <= max_len:
		return s
	return s[:max_len].rsplit(" ", 1)[0] + "..."


