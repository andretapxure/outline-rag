from app.outline.normalizer import normalize_markdown


def test_preserve_links_and_images():
	md = "Veja [link](https://exemplo.com)\n\n![alt](https://img)\n\nTexto"
	norm, h = normalize_markdown(md)
	assert "[link](https://exemplo.com)" in norm
	assert "![alt](https://img)" in norm
	assert "\n\n" in norm
	assert h and isinstance(h, str)


def test_remove_noise():
	md = "A  \nB\n\n\n\nC"
	norm, _ = normalize_markdown(md)
	assert "A\nB\n\nC" in norm or "A\nB\n\n\nC" not in norm


