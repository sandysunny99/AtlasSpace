"""Synthetic folder tree for UI tests, demos and screenshots. No real data."""
import os


def build(root):
    files = {
        "Projects/AtlasSpace/README.md": "# AtlasSpace\n\nSpatial file intelligence, local first.\n",
        "Projects/AtlasSpace/src/main.py": "def main():\n    print('hello')\n",
        "Projects/AtlasSpace/notes.txt": "Phase 3: explorer.\n",
        "Projects/Thesis/draft-v3.docx": "x" * 48000,
        "Projects/Thesis/figures/plot-01.png": None,
        "Projects/Thesis/references.bib": "@article{a, title={A}}\n",
        "Photos/2026/harbour.png": None,
        "Photos/2026/mountains.png": None,
        "Photos/2025/caf\u00e9 \u65e5\u672c.png": None,
        "Documents/Invoices/bank statement march.pdf": "%PDF-1.4 synthetic",
        "Documents/Reading list.md": "- Designing Data-Intensive Applications\n- The Pragmatic Programmer\n",
        "Documents/Budget 2026.csv": "month,amount\nJan,120\nFeb,90\n",
        "Downloads/setup-tool.zip": "z" * 120000,
        "Downloads/lecture-04.mp4": "v" * 400000,
        "Downloads/podcast.mp3": "a" * 90000,
        "Downloads/r\u00e9sum\u00e9 final (2).pdf": "%PDF synthetic",
        "todo.txt": "buy milk\n",
    }
    for rel, data in files.items():
        p = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(png(rel) if data is None else data.encode())
    os.makedirs(os.path.join(root, "Archive", "empty"), exist_ok=True)


def png(seed):
    """A small valid PNG with a gradient, so image previews have something to show."""
    import struct, zlib
    w, h = 96, 64
    k = sum(map(ord, seed)) % 7
    rows = b"".join(b"\0" + bytes(c for x in range(w) for c in (min(255, 40 + x * 2 + k * 20), 60 + y * 2, 90 + k * 15)) for y in range(h))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")
