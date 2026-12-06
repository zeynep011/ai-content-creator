"""Tests for the isolated interactive menu."""

from pathlib import Path

from src import interactive_menu


def test_menu_maps_number_to_myth_id_and_runs_preview(
    monkeypatch, tmp_path: Path, capsys
) -> None:
    monkeypatch.setattr(
        interactive_menu,
        "_load_myths",
        lambda _path: [
            {"id": "M-001", "statement": "First myth"},
            {"id": "M-002", "statement": "Second myth"},
        ],
    )
    monkeypatch.setattr(interactive_menu, "_approved_myth_ids", lambda: {"M-001"})
    monkeypatch.setattr(
        interactive_menu,
        "create_post_preview",
        lambda _draft_path: tmp_path / "preview.html",
    )
    calls: list[str] = []

    def fake_runner(myth_id: str) -> int:
        calls.append(myth_id)
        return 0

    result = interactive_menu.main(
        input_function=lambda _prompt: "1",
        cli_runner=fake_runner,
    )

    assert result == 0
    assert calls == ["M-001"]
    assert "Research available" in capsys.readouterr().out


def test_menu_rejects_non_numeric_selection(monkeypatch, capsys) -> None:
    monkeypatch.setattr(
        interactive_menu,
        "_load_myths",
        lambda _path: [{"id": "M-001", "statement": "First myth"}],
    )
    monkeypatch.setattr(interactive_menu, "_approved_myth_ids", lambda: set())

    result = interactive_menu.main(input_function=lambda _prompt: "M-001")

    assert result == 2
    assert "Please enter the number" in capsys.readouterr().out


def test_menu_does_not_create_preview_when_cli_fails(monkeypatch) -> None:
    monkeypatch.setattr(
        interactive_menu,
        "_load_myths",
        lambda _path: [{"id": "M-001", "statement": "First myth"}],
    )
    monkeypatch.setattr(interactive_menu, "_approved_myth_ids", lambda: set())
    preview_calls: list[bool] = []
    monkeypatch.setattr(
        interactive_menu,
        "create_post_preview",
        lambda _draft_path: preview_calls.append(True),
    )

    result = interactive_menu.main(
        input_function=lambda _prompt: "1",
        cli_runner=lambda _myth_id: 1,
    )

    assert result == 1
    assert preview_calls == []
