# UI/UX design system

Charcoal and orange, approved by the owner on 2026-12-11. Industrial and technical, not a purple-blue AI dashboard. Tokens live in `app/explorer.css` (`:root`).

## Colour tokens
| Token | Value | Use | Contrast on `--bg` |
|---|---|---|---|
| `--bg` | `#141414` | App background, list area | – |
| `--surface` | `#232323` | Raised controls, menus, dialogs | – |
| `--surface-2` | `#1b1b1b` | Sidebar, inspector, inputs | – |
| `--accent` | `#FF7A1A` | Selection marker, focus ring, primary button, folder icons, progress | 7.1:1 |
| `--accent-2` | `#FFB86B` | Secondary highlight: warnings, history op labels, active sort | 10.8:1 |
| `--text` | `#F5F5F5` | Primary text | 16.9:1 |
| `--muted` | `#A1A1AA` | Secondary text | 7.2:1 |
| `--faint` | `#74747C` | Labels, metadata | 4.0:1 (large or non-essential text only) |
| `--border` | `#353535` | Dividers, control outlines | – |
| `--danger` | `#FF6B6B` | Recycle actions, errors | 6.6:1 |

Contrast ratios computed with the WCAG 2.x relative-luminance formula. The primary button uses `--accent-ink` (`#141414`) on orange (7.1:1).

## Type, spacing, shape
- UI text: system UI font (Segoe UI Variable on Windows), 13 px base. Metadata (sizes, dates, paths): system monospace, 11.5–12 px.
- Radius 6 px for controls, 8–10 px for menus and dialogs. Row height 32 px; toolbar 44 px.
- No gradients except the loading skeleton shimmer; no glass; shadows only on floating layers (menus, dialogs, toasts).

## Motion
| Where | Duration | Purpose |
|---|---|---|
| Hover, selection, tabs | 90–140 ms | Feedback |
| Menus, palette, dialogs | 110–120 ms scale/fade | Show where the layer came from |
| Activity drawer, toasts | 160–180 ms rise | Draw attention without blocking |
| Size bars | 420 ms grow | Show proportion |
`prefers-reduced-motion: reduce` cuts every animation and transition to 1 ms (tested in `test_reduced_motion`).

## Layout
Top bar (tabs, command palette, activity) · resizable sidebar (locations, favorites, recent, folder tree) · main pane (history buttons, breadcrumbs, filter/search, view and sort controls, list or grid) · resizable inspector (preview, properties, actions, folder size) · bottom activity drawer (jobs with progress and cancel, history with undo).
Below 860 px wide the sidebar becomes an overlay and the inspector hides (Ctrl+I or the info button).

## Keyboard
| Keys | Action |
|---|---|
| Arrows, Home, End, PageUp/Down | Move; Shift extends the selection; Space toggles |
| Enter / Backspace | Open folder / up one level |
| Alt+Left / Alt+Right | Back / forward |
| Type letters | Jump to a matching name |
| F2 / Delete | Rename / send to Recycle Bin (with confirmation) |
| Ctrl+C, Ctrl+X, Ctrl+V | Copy, cut, paste (never overwrites; asks Skip or Keep both) |
| Ctrl+Z | Undo the last move, rename, copy or new folder |
| Ctrl+K | Command palette |
| Ctrl+Shift+S / Ctrl+Shift+D | Storage / duplicates panel |
| Ctrl+F | Filter; Enter searches subfolders |
| Ctrl+T, Ctrl+W, Ctrl+Tab | New, close, next tab |
| Ctrl+1 / Ctrl+2 | List / grid |
| Ctrl+B, Ctrl+I, Ctrl+J | Sidebar, inspector, activity |
| Ctrl+Shift+N, F5 | New folder, refresh |
| Shift+F10 or Menu key | Context menu |

## Accessibility
Listbox with `aria-multiselectable` and `aria-activedescendant`; tree with `treeitem`; dialogs are modal and return focus; progress bars expose `aria-valuenow`; toasts use live regions; visible orange focus ring on every control. Not yet tested with a screen reader (see Known limitations).

## Rules (anti-slop)
One accent. Dense, aligned data over decorative cards. Every animation explains a change. Icons are simple 24-px strokes drawn for this project. No stock illustrations, no gradients on surfaces, no emoji in the UI.

## Tools considered
Motion, Anime.js, shadcn/ui, Radix UI and Lucide were reviewed but not added: the explorer has no framework, CSS transitions cover the motion it needs, and each would be a new dependency. Revisit if the UI moves to React (see roadmap).
