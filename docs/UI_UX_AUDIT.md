# UI/UX audit (v0.1 app)

Screens: Overview, Asset Atlas (3D Landscape, Layers, Storage, Network; 2D topology and radial), File Explorer, Knowledge Explorer (topics, 3D network), Projects, Smart Collections, Relationship Analysis, Storage Intelligence, Organization Review, Duplicate Analysis, Activity Timeline, Copilot (rule-based), Data Sources, Scan History, Self-test, Settings.

What works and should stay:
- Dark charcoal + single orange accent; mono for data, sans for prose.
- Read-only and snapshot badges always visible; Current vs Proposed toggle.
- Inspector panel on selection; search jumps to the 3D object.
- Reduced-motion setting; 2D fallback when WebGL fails; in-app self-test.

Problems:
- Too many top-level screens for a v0.1; several overlap (Relationship Analysis vs Knowledge network, Projects vs Smart Collections).
- The Atlas toolbar wraps into three rows at narrow widths.
- Network view gets dense above ~200 nodes; labels limited to hubs.
- No loading state for large `data.json` beyond a message; no empty-state guidance when no scan exists.
- Frame rate and accessibility (screen reader on the 3D canvas) not measured.

Screenshots (synthetic data): `images/landscape.png`, `images/network.png`.
