import hashlib


def sha1_of_text(text: str) -> str:
	return hashlib.sha1(text.encode("utf-8")).hexdigest()


