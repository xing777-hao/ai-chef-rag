from app.agents import model_factory


def test_chat_model_disables_thinking_by_default(monkeypatch) -> None:
    captured: dict[str, object] = {}

    def fake_init_chat_model(**kwargs):
        captured.update(kwargs)
        return object()

    monkeypatch.setattr(model_factory, "init_chat_model", fake_init_chat_model)
    monkeypatch.delenv("DASHSCOPE_ENABLE_THINKING", raising=False)

    model_factory.create_chat_model()

    assert captured["extra_body"] == {"enable_thinking": False}


def test_chat_model_can_enable_thinking_explicitly(monkeypatch) -> None:
    captured: dict[str, object] = {}

    def fake_init_chat_model(**kwargs):
        captured.update(kwargs)
        return object()

    monkeypatch.setattr(model_factory, "init_chat_model", fake_init_chat_model)
    monkeypatch.setenv("DASHSCOPE_ENABLE_THINKING", "true")

    model_factory.create_chat_model()

    assert captured["extra_body"] == {"enable_thinking": True}
