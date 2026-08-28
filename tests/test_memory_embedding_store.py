from datetime import date, timezone
import json
from pathlib import Path

import pytest

from dust_core.memory_embedding_store import (
    MemoryEmbeddingStore,
)


def test_embedding_store_upserts_and_gets():
    store = MemoryEmbeddingStore(
        Path("embeddings.json")
    )

    record = store.upsert(
    kind="conversation",
    source_key="2026-08-20",
    model_name="test-embedding-model",
    content_hash="hash-a",
    vector=(0.1, 0.2, 0.3),
)

    assert record.kind == "conversation"
    assert record.source_key == "2026-08-20"
    assert record.model_name == "test-embedding-model"
    assert record.vector == (0.1, 0.2, 0.3)
    assert record.dimension == 3

    assert store.get(
        "conversation",
        "2026-08-20",
    ) == record


def test_embedding_store_updating_preserves_creation_time():
    store = MemoryEmbeddingStore(
        Path("embeddings.json")
    )

    first = store.upsert(
        kind="long_term",
        source_key="user_name",
        model_name="model-a",
        content_hash="hash-a",
        vector=(1.0, 0.0), 
    )

    second = store.upsert(
    kind="long_term",
    source_key="user_name",
    model_name="model-a",
    content_hash="hash-b",
    vector=(0.0, 1.0),
)

    assert second.created_at == first.created_at
    assert second.updated_at is not None
    assert second.vector == (0.0, 1.0)


def test_embedding_store_lists_in_stable_order():
    store = MemoryEmbeddingStore(
        Path("embeddings.json")
    )

    store.upsert(
        kind="long_term",
        source_key="z",
        model_name="model",
        content_hash="hash-b",
        vector=(1.0,),
    )

    store.upsert(
        kind="conversation",
        source_key="2026-08-20",
        model_name="model",
        content_hash="hash-b",
        vector=(2.0,),
    )

    store.upsert(
        kind="long_term",
        source_key="a",
        model_name="model",
        content_hash="hash-b",
        vector=(3.0,),
    )

    records = store.list_embeddings()

    assert [
        (record.kind, record.source_key)
        for record in records
    ] == [
        ("conversation", "2026-08-20"),
        ("long_term", "a"),
        ("long_term", "z"),
    ]


def test_embedding_store_delete_and_clear():
    store = MemoryEmbeddingStore(
        Path("embeddings.json")
    )

    store.upsert(
        kind="long_term",
        source_key="user_name",
        model_name="model",
        content_hash="hash-b",
        vector=(1.0,),
    )

    assert store.delete(
        "long_term",
        "user_name",
    ) is True

    assert store.delete(
        "long_term",
        "user_name",
    ) is False

    store.upsert(
        kind="conversation",
        source_key="2026-08-20",
        model_name="model",
        content_hash="hash-b",
        vector=(1.0,),
    )

    store.clear()

    assert store.list_embeddings() == ()


def test_embedding_store_persists(tmp_path: Path):
    path = tmp_path / "embeddings.json"

    store = MemoryEmbeddingStore.load_or_create(path)

    store.upsert(
        kind="long_term",
        source_key="favorite_language",
        model_name="test-model",
        content_hash="hash-b",
        vector=(0.25, 0.5, 0.75),
    )

    store.save()

    loaded = MemoryEmbeddingStore.load(path)

    record = loaded.get(
        "long_term",
        "favorite_language",
    )

    assert record is not None
    assert record.vector == (
        0.25,
        0.5,
        0.75,
    )


def test_embedding_store_rejects_bad_schema(
    tmp_path: Path,
):
    path = tmp_path / "embeddings.json"

    path.write_text(
        '{"schema_version": 999, "embeddings": []}',
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        MemoryEmbeddingStore.load(path)


def test_embedding_store_rejects_invalid_vectors():
    store = MemoryEmbeddingStore(
        Path("embeddings.json")
    )

    with pytest.raises(ValueError):
        store.upsert(
            kind="long_term",
            source_key="test",
            model_name="model",
            content_hash="hash-b",
            vector=(),
        )

    with pytest.raises(ValueError):
        store.upsert(
            kind="long_term",
            source_key="test",
            model_name="model",
            content_hash="hash-b",
            vector=(float("nan"),),
        )

    with pytest.raises(ValueError):
        store.upsert(
            kind="long_term",
            source_key="test",
            model_name="model",
            content_hash="hash-b",
            vector=(float("inf"),),
        )

def test_embedding_record_reports_dimension():
    store = MemoryEmbeddingStore(
        Path("embeddings.json")
    )

    record = store.upsert(
        kind="conversation",
        source_key="2026-08-22",
        model_name="test-model",
        content_hash="hash-b",
        vector=(1.0, 2.0, 3.0),
    )

    assert record.dimension == 3

def test_embedding_store_rejects_corrupt_dimension(tmp_path):
    path = tmp_path / "embeddings.json"

    store = MemoryEmbeddingStore(path)

    store.upsert(
        kind="conversation",
        source_key="2026-08-22",
        model_name="test-model",
        content_hash="hash-b",
        vector=(1.0, 2.0, 3.0),
    )
    store.save()

    payload = json.loads(
        path.read_text(encoding="utf-8")
    )

    payload["embeddings"][0]["dimension"] = 99

    path.write_text(
        json.dumps(payload),
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        MemoryEmbeddingStore.load(path)

def test_embedding_store_compatibility(tmp_path):
    path = tmp_path / "embeddings.json"

    store = MemoryEmbeddingStore(path)

    store.upsert(
        kind="conversation",
        source_key="2026-08-22",
        model_name="test-model",
        content_hash="hash-b",
        vector=(1.0, 2.0, 3.0),
    )

    assert store.is_compatible(
            "conversation",
            "2026-08-22",
            "test-model",
            "hash-b",
            3,
        )

    assert not store.is_compatible(
            "conversation",
            "2026-08-22",
            "test-model",
            "hash-a",
            384,
        )

    assert not store.is_compatible(
            "conversation",
            "2026-08-22",
            "other-model",
            "hash-a",
            3,
        )
    
def test_embedding_store_detects_changed_content_hash():
    store = MemoryEmbeddingStore(
        Path("embeddings.json")
    )

    store.upsert(
        kind="conversation",
        source_key="2026-08-22:1",
        model_name="test-model",
        content_hash="hash-a",
        vector=(1.0, 2.0, 3.0),
    )

    assert store.is_compatible(
        "conversation",
        "2026-08-22:1",
        "test-model",
        "hash-a",
        3,
    )

    assert not store.is_compatible(
        "conversation",
        "2026-08-22:1",
        "test-model",
        "hash-b",
        3,
    )

def test_embedding_store_rejects_empty_content_hash():
    store = MemoryEmbeddingStore(
        Path("embeddings.json")
    )

    with pytest.raises(ValueError):
        store.upsert(
            kind="conversation",
            source_key="2026-08-22:1",
            model_name="test-model",
            content_hash="",
            vector=(1.0, 2.0, 3.0),
        )