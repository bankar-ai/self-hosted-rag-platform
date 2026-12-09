"""Embedding input carries the document and section label; stored text does not change (ERP-138)."""

import uuid
from types import SimpleNamespace

from app.embedding import service
from app.ingestion.schemas import Chunk


class _FakeClient:
    def __init__(self) -> None:
        self.inputs: list[str] = []

    def embed(self, texts):
        self.inputs = list(texts)
        return [[0.1, 0.2] for _ in texts]


class _FakeIndex:
    def add(self, owner_id, vector_ids, vectors) -> None:
        pass


class _FakeSession:
    def __enter__(self):
        return self

    def __exit__(self, *exc) -> None:
        return None

    def commit(self) -> None:
        pass


def test_embedding_input_has_document_and_section_but_stored_chunk_text_is_unchanged(monkeypatch) -> None:
    saved: list[Chunk] = []

    def fake_save(session, document_id, source_filename, chunks, owner_id, parsing_confidence):
        saved.extend(chunks)
        return [SimpleNamespace(vector_id=index) for index, _ in enumerate(chunks)]

    monkeypatch.setattr(service, "get_session_factory", lambda: _FakeSession)
    monkeypatch.setattr(service, "save_document_and_chunks", fake_save)
    chunk = Chunk(
        chunk_id="c0",
        document_id="d0",
        chunk_index=0,
        text="Exit load: 0.50%.",
        section_path=["Load structure"],
        page_start=1,
        page_end=1,
        char_count=17,
        parser_used="fast",
        source_filename="zephyr-gamma-balanced-factsheet.pdf",
    )
    client = _FakeClient()

    service.embed_and_persist(
        "d0",
        chunk.source_filename,
        [chunk],
        uuid.uuid4(),
        settings=SimpleNamespace(faiss_index_dir="unused", dimension=2),
        embedding_client=client,
        faiss_index_store=_FakeIndex(),
    )

    assert client.inputs == [
        "Document: zephyr-gamma-balanced-factsheet | Section: Load structure\nExit load: 0.50%."
    ]
    assert [c.text for c in saved] == ["Exit load: 0.50%."]
