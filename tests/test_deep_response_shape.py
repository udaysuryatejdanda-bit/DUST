import ollama


def test_inspect_deep_response():
    response = ollama.generate(
        model="richardyoung/qwythos-9b-abliterated:Q4_K_M",
        prompt="Say hello briefly.",
        think=True,
        stream=False,
    )

    print("\nRESPONSE:", repr(response.response))
    print("THINKING:", repr(getattr(response, "thinking", None)))

    assert response.response is not None
    