"""Show which Gemini models your key can use: python -m src.list_models"""
from . import gemini


def main():
    for m in gemini.client().models.list():
        actions = getattr(m, "supported_actions", None) or []
        if "embedContent" in actions or "generateContent" in actions:
            print(f"{m.name:45} {', '.join(a for a in actions if a in ('embedContent', 'generateContent'))}")


if __name__ == "__main__":
    main()
