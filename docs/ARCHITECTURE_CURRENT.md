# Current architecture (v0.1)

```mermaid
flowchart TB
  subgraph Local machine
    R[Chosen folders] -->|scandir, stat, no follow| S[scan_universe.py]
    S --> O1[(scan_meta.json\nfile_index.csv\nfolder_index.json)]
    O1 --> A[analyze_universe.py]
    R -.->|read-only hashing of same-size candidates| A
    A --> O2[(universe_data.json\nvirtual_index.csv\nduplicates.csv\nREPORT.md\nproposed manifest)]
    O2 -->|manual copy| D[app/data.json]
    D --> W[app/index.html]
    O2 --> M[apply_moves.py]
    U((Owner)) -->|approved IDs file| M
    M -->|os.rename, same drive, no overwrite| R
    M --> L[(movement_log.csv)]
  end
  CDN[app/vendor: three.js r170] --> W
```

| Concern | Actual implementation |
|---|---|
| Frontend | One HTML file, vanilla JS, SVG + three.js (WebGL), own camera controls, own force layout and treemap |
| Desktop runtime | None (browser or Claude artifact) |
| Backend | None; batch Python scripts |
| Filesystem access | Python `os.scandir`, `DirEntry.stat(follow_symlinks=False)`; Windows file attributes for OneDrive placeholders |
| State | In-memory JS; settings in `localStorage` |
| Storage | CSV and JSON files in the output folder |
| AI | None |
| IPC | None (files) |
| Error handling | Scanner records unreadable entries and continues; mover skips and logs every refused move |
| Packaging | None |
