# Changelog

All notable changes to JAMM Pad. The app is a single `index.html`; see the version list below.

## 3.0.0 (2027-01-01)

JAMM Pad is rebuilt from the ground up. Drawings from every earlier version still open.

### New
- A new look, and the background can be any picture or color.
- 24 brushes on a new engine, with a tuning panel, a pressure curve, and brushes you can save and share as `.jambrush` files.
- Comic pages with panel layouts, and speech, thought, shout, whisper and caption bubbles you can edit later.
- Selections can be moved, sized, turned and flipped. Brushes stay inside them.
- Five backgrounds to draw over.
- Automatic saving of the last eight drawings.
- `jamm.run()` lets another program draw.

### Kept
- Animation with GIF and sprite sheet export, layers and blend modes, lasso and wand, text, adjust, symmetry, pen only, two-finger undo, game controller, offline use.

### Not in this version
- Layer masks, pixel grid, gradient fill, timelapse, reference picture, palette files, blur and pixelate. Masks in old files are applied when the file opens.
- The pattern painter that was labelled "AI Painter".
- The old version is at tag `v1.3.0`.

### Fixed
- Updating JAMM Pad deleted the offline copies of other apps on the same address.

## 1.3.0 — 2026-12-20

### Added
- **Layer blend modes** — Normal, Multiply, Screen, Overlay, Darken, Lighten, Color Dodge, Color Burn, Hard Light, Soft Light, Difference, Exclusion, Hue, Saturation, Color, Luminosity. Used by the view and by every export (PNG, GIF, sprite sheet, frame thumbnails).
- **Layer masks** — hide parts of a layer without erasing them. Add / Edit / Clear / Del in the Layers panel; with Edit on, the Eraser hides and other brushes reveal, and hidden parts show red.
- **Lasso** (`Q`) and **Magic wand** (`W`) selections, with a wand tolerance slider. Move, cut, copy and paste work on the selected shape.
- **Adjust** panel — brightness, contrast, saturation and hue with a live preview, then Apply (one undo step).
- **Bigger canvases** — 1280x800, 1600x1000, 1920x1200, 2560x1600 and 2048x2048. All frames, layers and masks scale to fit.
- **Pen only** mode — switches on the first time a stylus touches the canvas; fingers then pan and zoom instead of drawing. Toggle under Tool options.
- **Steady** slider — smooths shaky strokes.
- **Two-finger tap = undo, three-finger tap = redo.**
- AI Painter draws denser scenes with a fine grain pass and smoother skies.
- `tests/test_app.py` — browser checks (Playwright).

### Changed
- `.jam` files, saved projects and autosave now keep each layer's blend mode and mask. Older files still open.
- Undo keeps fewer steps on large canvases and on phones so memory stays bounded; a memory guard refuses frames, layers or canvas sizes the device cannot hold.
- Strokes use every pen sample the browser reports (coalesced pointer events) for smoother lines.
- Bigger buttons and sliders on touch screens; the app respects notches and home bars.
- Service-worker cache bumped to `jamm-pad-v4`.

### Fixed
- **Blur did nothing in Safari** (iPhone, iPad, Mac): it relied on canvas filters, which Safari lacks. Blur and Adjust are now computed directly.
- Starting a pinch left a stray dot or stroke (and an undo step) from the first finger.
- After a rectangle select, moving the mouse kept resizing the selection and the next tool could draw while hovering.
- Picking a colour or placing a polygon point no longer wipes the redo history.

## 1.2.0 — 2026-10-13

### Added
- **Animation frames** — each frame carries its own layer stack. Duplicate (+), Blank, Delete, previous/next (`,` / `.`), onion skin of the previous frame, Play/Stop at 1–24 fps.
- **Animated GIF export** — pure-JS GIF89a writer (popularity palette, 256 colours per frame, LZW), no external code.
- **Sprite sheet export** — all frames in one horizontal PNG strip.
- **PNG export at 1x / 2x / 4x** (nearest-neighbour, pixel-crisp) and an optional **transparent** background.
- **Autosave** to IndexedDB a few seconds after each change, with a *Restore autosave* button on next launch.
- **Palette editor** — add the Left colour, remove, reset; **import / export GIMP `.gpl` and plain `.hex`** lists. Palette persists on the device.
- **Text tool** — click to place; Sans / Serif / Mono, bold; size follows the Size slider; honours symmetry, flow and glow.
- **Pixel-art mode** — grid overlay and snapping for every tool (2–32 px cells); lines, rects and ellipses are rasterised as whole cells.
- **Pen pressure** — stylus pressure scales the brush (PointerEvent `pressure`), toggle in Tool options.
- **Flood fill tolerance** slider (0–160).
- **Three new AI Painter scenes**: volcano, hot-air balloons, snowy village (plus new Surprise prompts).
- Keyboard: single-key tool shortcuts (`P E L R O Y F G I A M T`), `X` swap colours, `Esc` cancel, `Ctrl+Shift+Z` redo.
- Version tag in the title bar and Controls overlay.

### Changed
- `.jam` files are now **v2** (frames + fps). v1 files still import; v2 exports also keep a top-level `layers` entry so v1 readers get the first frame.
- Service-worker cache bumped to `jamm-pad-v3` so installed PWAs pick up the update.
- Layer thumbnails are rendered from a small canvas instead of encoding the full 1280x800 layer each refresh (much faster undo / layer switching).

### Fixed
- Flood fill could loop forever when the fill colour was within tolerance of the target colour (no visited mask). Now uses a visited mask and index-based stack.
- Undo / redo entries pointed at the wrong layer after adding, deleting or reordering layers (could throw on a deleted index). Indices are remapped and clamped.
- Loading a project with an empty layer list never finished; now guarded.
- Layer ops now commit a floating selection first instead of dropping it.
- Removed a dead `Calligraphy` style branch.

## 1.1.1
- Scene polish: edge fill, window placement, denser mandalas.

## 1.1.0
- Offline AI Painter, `.jam` import/export, accessibility polish.

## 1.0.0
- First release: single-file offline paint app, PWA, download button.
