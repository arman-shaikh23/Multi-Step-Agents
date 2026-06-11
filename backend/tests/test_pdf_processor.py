"""PDF processing tests."""

from app.rag.pdf_processor import chunk_text


class TestPDFProcessor:
    def test_chunk_text(self):
        text = " ".join(["word"] * 200)
        chunks = chunk_text(text, chunk_size=100, overlap=20)
        assert len(chunks) > 1
        assert all(len(c) <= 120 for c in chunks)

    def test_empty_text(self):
        assert chunk_text("") == []
        assert chunk_text("   ") == []
