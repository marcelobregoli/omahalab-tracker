from pathlib import Path


def read_text(path: Path) -> str:
    """Read poker client exports with BOM-aware UTF and safe fallback detection."""
    raw = path.read_bytes()
    for codec in ("utf-8-sig", "utf-16", "utf-16-le", "utf-16-be"):
        try:
            text = raw.decode(codec)
            if text.count("\ufffd") == 0 and text.count("\x00") < max(1, len(text) // 100):
                return text.replace("\x00", "")
        except UnicodeError:
            pass
    return raw.decode("utf-8", errors="replace")
