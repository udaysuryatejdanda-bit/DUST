import pytest

from dust_core.local_embedding_provider import (
    MultilingualE5EmbeddingProvider,
)


class FakeSentenceTransformer:
    """Fake model used to test the provider without downloading anything."""

    def __init__(self):
        self.calls = []

    def encode(
        self,
        text,
        normalize_embeddings=False,
    ):
        self.calls.append(
            (
                text,
                normalize_embeddings,
            )
        )

        return [0.1, 0.2, 0.3]


def test_embedding_provider_model_name():
    model = FakeSentenceTransformer()

    provider = MultilingualE5EmbeddingProvider(
        model=model,
    )

    assert (
        provider.model_name
        == "intfloat/multilingual-e5-small"
    )


def test_embedding_provider_embeds_query():
    model = FakeSentenceTransformer()

    provider = MultilingualE5EmbeddingProvider(
        model=model,
    )

    embedding = provider.embed_query(
        "What is my name?"
    )

    assert embedding == (
        0.1,
        0.2,
        0.3,
    )

    assert model.calls == [
        (
            "query: What is my name?",
            True,
        )
    ]


def test_embedding_provider_embeds_document():
    model = FakeSentenceTransformer()

    provider = MultilingualE5EmbeddingProvider(
        model=model,
    )

    embedding = provider.embed_document(
        "The user's name is Surya."
    )

    assert embedding == (
        0.1,
        0.2,
        0.3,
    )

    assert model.calls == [
        (
            "passage: The user's name is Surya.",
            True,
        )
    ]


def test_embedding_provider_rejects_empty_query():
    provider = MultilingualE5EmbeddingProvider(
        model=FakeSentenceTransformer(),
    )

    with pytest.raises(ValueError):
        provider.embed_query("   ")


def test_embedding_provider_rejects_empty_document():
    provider = MultilingualE5EmbeddingProvider(
        model=FakeSentenceTransformer(),
    )

    with pytest.raises(ValueError):
        provider.embed_document("")


def test_embedding_provider_loads_lazily_on_first_use():
    created = {}

    class FakeModel:
        def __init__(self, model_name, device):
            created["model_name"] = model_name
            created["device"] = device

        def encode(
            self,
            text,
            normalize_embeddings=False,
        ):
            return [1.0]

    import sys
    import types

    fake_module = types.ModuleType(
        "sentence_transformers"
    )
    fake_module.SentenceTransformer = FakeModel

    previous = sys.modules.get(
        "sentence_transformers"
    )

    sys.modules["sentence_transformers"] = fake_module

    try:
        provider = MultilingualE5EmbeddingProvider()

        assert created == {}

        embedding = provider.embed_query(
            "test query"
        )

        assert embedding == (1.0,)

        assert (
            created["model_name"]
            == "intfloat/multilingual-e5-small"
        )

        assert created["device"] == "cpu"
    finally:
        if previous is None:
            sys.modules.pop(
                "sentence_transformers",
                None,
            )
        else:
            sys.modules["sentence_transformers"] = previous

def test_embedding_provider_warm_up_loads_model_once():
    created = []

    class FakeModel:
        def __init__(self, model_name, device):
            created.append((model_name, device))

        def encode(
            self,
            text,
            normalize_embeddings=False,
        ):
            return [1.0]

    import sys
    import types

    fake_module = types.ModuleType(
        "sentence_transformers"
    )
    fake_module.SentenceTransformer = FakeModel

    previous = sys.modules.get(
        "sentence_transformers"
    )

    sys.modules["sentence_transformers"] = fake_module

    try:
        provider = MultilingualE5EmbeddingProvider()

        assert created == []

        provider.warm_up()
        provider.warm_up()

        assert created == [
            (
                "intfloat/multilingual-e5-small",
                "cpu",
            )
        ]
    finally:
        if previous is None:
            sys.modules.pop(
                "sentence_transformers",
                None,
            )
        else:
            sys.modules["sentence_transformers"] = previous