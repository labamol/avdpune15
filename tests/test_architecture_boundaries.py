from pathlib import Path


def test_core_and_agents_do_not_import_llms() -> None:
    root = Path(__file__).resolve().parents[1] / "app"
    for folder in (root / "core", root / "agents"):
        for path in folder.rglob("*.py"):
            content = path.read_text(encoding="utf-8")
            assert "langchain_openai" not in content
            assert "from openai" not in content
