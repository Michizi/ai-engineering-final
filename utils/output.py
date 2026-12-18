from pathlib import Path


OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"


def save_markdown(content: str, filename: str = "project_plan.md") -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    destination = OUTPUT_DIR / filename
    destination.write_text(content, encoding="utf-8")
    return destination
