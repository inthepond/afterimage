# Afterimage Frontend Redesign — Design Spec

**Date:** 2026-05-06
**Scope:** Complete redesign of `frontend/` — visual language, layout, and interaction model.
**Backend:** Unchanged. Existing FastAPI endpoints in `src/afterimage/server/` are kept as-is.

---

## 1. Goal

Replace the current generic dark-mode + Tailwind-default frontend with a UI whose visual language *is* the product. Afterimage is a tool for searching personal reference libraries by feeling — the interface should feel like an artifact a designer would keep, not an admin panel.

The redesign collapses the current three-pane tool layout (top bar + sidebar + grid + modal) into a single search-first surface with no sidebar and no filter chrome. Every feature in the existing backend is preserved, but each one finds a new home that doesn't compete with the search input for attention.

---

## 2. Visual Language — "Warm Paper"

A warm, paper-toned interpretation of brutalist structure. Soft enough to feel hand-made; structured enough to read as a tool.

**Palette**
- `--bg`: `#faf3e7` — warm cream paper
- `--ink`: `#3d2f24` — dark warm brown (primary text)
- `--ink-soft`: `#7a6a55` — muted brown (secondary text, query placeholder)
- `--ink-faint`: `#a89070` — faint brown (labels, counts, hints)
- `--rule`: `#e8d8b8` — divider lines
- `--rule-soft`: `#d4c4a8` — softer dividers
- `--accent`: `#3d2f24` — same as ink (selection underline, focused border)
- Image swatches in mockups use earth tones — `#c89a7a`, `#7d6f5c`, `#e8c9a0`, `#3d3528`, `#a87a5a`, `#d4b890`. These are not theme tokens; they're sample data colors.

**Typography**
- **Display / serif** — Georgia (system fallback). Used italic for the hero question, current query breadcrumb, and the wordmark. No bold weights.
- **Body / sans** — Inter (with `-apple-system` fallback). Body copy, list labels, button text.
- **Mono / labels** — JetBrains Mono (with `SF Mono` fallback). All-caps small labels with `letter-spacing: 1.5px`, image counts, ⌘K hints, status text.
- Type scale (px): mono labels `8–10`, body `11–13`, breadcrumb `14`, wordmark `15`, hero question `22`.

**Texture and shape**
- Borders: `1px solid var(--rule)` for layout dividers; `1.5px solid var(--ink)` for the search-bar underline.
- Border-radius: `3px` on image thumbnails. No rounded corners elsewhere.
- No drop shadows. No gradients. No glows.
- Image fade-in animation on load (300ms ease-in) is preserved.

**Why this language**
Brutalist structure (visible dividers, mono labels, exposed counts) reads as "tool"; the warm cream + serif italic reads as "personal archive." The combination matches Afterimage's positioning — local-first, intimate, for one creative — without going either generic-tool or generic-Notion.

---

## 3. Layout

The app is a single full-window surface with two states: **empty** (no active query) and **results** (active query).

### 3.1 Empty state

```
┌──────────────────────────────────────────────────────┐
│  afterimage                              1,247 IMAGES│
│                                                       │
│                                                       │
│              what does it feel like?                  │
│           ─────────────────────────────               │
│                                                       │
│        TYPE A FEELING · DROP AN IMAGE · PASTE A COLOR │
│                                                       │
└──────────────────────────────────────────────────────┘
```

- Header (top): wordmark left (`afterimage`, Georgia italic 15px), image count right (mono 9px).
- Vertical center: hero question in Georgia italic 22px (`#7a6a55`), then a 520px-wide input with a `1.5px` ink underline. Below the input, a mono 9px hint reads `TYPE A FEELING · DROP AN IMAGE · PASTE A COLOR`.
- The page background is a drop target for ingestion; the input itself is a drop target for similar-image search. See § 4.1 and § 4.4 for the disambiguation rule.
- If the library is empty (`total_images === 0`), the hero question is replaced with `drop images anywhere to begin`, and the hint line disappears. The input remains, disabled.

### 3.2 Results state

```
┌──────────────────────────────────────────────────────┐
│  afterimage  golden hour, warm grain     42 RESULTS  │
├──────────────────────────────────────────────────────┤
│  ┌────┐ ┌──────┐ ┌────┐ ┌────┐ ┌────┐                │
│  │    │ │      │ │    │ │    │ │    │                │
│  │    │ │      │ └────┘ │    │ └────┘                │
│  └────┘ └──────┘ ┌────┐ └────┘ ┌────┐                │
│  ┌────┐ ┌────┐   │    │ ┌────┐ │    │                │
│  │    │ │    │   └────┘ │    │ └────┘                │
└──────────────────────────────────────────────────────┘
```

- Header collapses to a single row: wordmark · current query (Georgia italic 14px, ink, with underline) · result count (mono 9px right).
- The current query is clickable: clicking it clears the query and returns to the empty state.
- A `1px` rule separates the header from results.
- Results: uneven masonry, 5 columns on desktop, 3 on tablet, 2 on mobile. Each thumbnail respects original aspect ratio. `gap: 6px`. `border-radius: 3px`.
- Click a thumbnail → opens **detail overlay** (§ 4.2).
- Scroll loads more (existing pagination on `/search`).

### 3.3 No sidebar, no filter chrome

There is no left sidebar, no mode toggle (Vibe / Color / Similar / Web), no collection list, no settings tab visible in the main surface. The search input is the only persistent control. Everything else lives in **⌘K** (§ 5) or in the **detail overlay** (§ 4.2).

---

## 4. Components

### 4.1 Smart search input

A single input field handles three intents, auto-detected from input shape:

| Input shape | Intent | Backend call |
|---|---|---|
| Plain text | Semantic search (CLIP) | `POST /search/text` |
| File dropped on input | Similar-image search | `POST /search/similar` (multipart) |
| Hex color pasted (`#rrggbb` or `#rgb`) | Color search | `POST /search/color` |
| Text containing `#tagname` | Filtered search — restricts to images in collection `tagname` | Append `collection=tagname` to whichever query type is active |

**Tag syntax (collections-as-tags).** `#warm` alone restricts the gallery to that collection (no semantic query). `#warm golden hour` restricts to `warm` and runs a semantic search inside it. Multiple tags AND together: `#warm #moody`. Typing `#` opens an inline autocomplete listing existing collection names (read from `GET /collections`).

**Input behavior**
- Debounced at 250ms after the last keystroke before issuing a search.
- `Enter` forces an immediate search.
- `Escape` clears the query and returns to empty state.
- The input is always present at the top of the screen; in results state it sits in the header row inline with the wordmark.
- File drop on the input field (or anywhere on the page when no query is active) initiates similar-image search instead of ingestion. **Disambiguation rule:** drop while focused in the input → similar search; drop on the page background → ingest. The cursor changes to indicate which.

### 4.2 Detail overlay

Clicking a thumbnail opens a full-width overlay with three regions:

```
┌──────────────────────────────────────────────────────┐
│  ╳                                                    │
│  ┌──────────────────┐    metadata                    │
│  │                  │    ─────────                   │
│  │     IMAGE        │    filename.jpg                │
│  │                  │    1920 × 1080  ·  324 KB      │
│  │                  │                                │
│  └──────────────────┘    palette                     │
│                          ▢ ▢ ▢ ▢ ▢                   │
│                                                       │
│                          reverse prompt              │
│                          ─────────────               │
│                          "warm golden hour…"         │
│                                                       │
│                          ───── #tags ─────           │
│                          warm  moody  +              │
│                                                       │
│  similar                                              │
│  ─────────                                            │
│  ┌──┐ ┌──┐ ┌──┐ ┌──┐ ┌──┐ ┌──┐ ┌──┐                  │
│  └──┘ └──┘ └──┘ └──┘ └──┘ └──┘ └──┘                  │
└──────────────────────────────────────────────────────┘
```

- **Left:** image at original aspect ratio, max 70% of viewport.
- **Right:** metadata (mono labels, ink body), then **palette** (5 swatches with hex on hover; clicking a swatch closes the overlay and runs a color search), then **reverse prompt** (existing `/reverse-prompt` endpoint output, displayed as a Georgia italic block quote), then **#tags** — pills of collections this image belongs to, with a `+` button to add to a collection (autocomplete or create-new).
- **Bottom:** **similar** — horizontal scroll row of similar thumbnails (existing `/search/similar?id=…`).
- `Escape` or click outside closes. `←` / `→` navigates to prev / next thumbnail in the current result set (no overlay re-mount; image swaps in place).

### 4.3 Web search fallback

When a search returns zero local results, the empty results area shows a single line in mono 9px: `NO MATCHES LOCALLY — SEARCH THE WEB?` Clicking expands web results inline below (existing `/search/web`). No checkbox or mode toggle — the prompt only appears on local-empty.

### 4.4 Ingest flow

- Drag files onto the page background → uploads via existing `/ingest`.
- A bottom-of-screen toast strip (mono 9px) shows progress: `INGESTING 12 / 47 · WARM_LIGHT_03.JPG`. The strip auto-dismisses 2s after completion.
- No modal, no overlay during ingest; the user can keep searching while files index.
- The existing `IngestProgress` and websocket connection are reused.

---

## 5. ⌘K command palette

A single keyboard-shortcut surface that holds every secondary feature so the main surface stays bare.

**Trigger:** `⌘K` (mac) / `Ctrl+K` (others). Also accessible via the small `⌘K` mono hint shown in the top right of empty state.

**Commands**
- `Watch folder…` — opens a dialog to add a folder to the auto-import watch list (existing watch backend).
- `Stop watching <folder>` — for each watched folder.
- `Export selected as ZIP` — bulk export from current result set (existing export backend). Disabled when result set is empty.
- `Create collection…` — prompts for a name; collection becomes available as `#name` in search.
- `Rename collection <name>` / `Delete collection <name>` — for each existing collection.
- `Open library folder` — reveals the on-disk library in Finder/Explorer.
- `About / Version` — shows version, image count, index size.

The palette uses the same warm-paper styling (cream background, ink text, mono labels for keyboard shortcuts on the right of each row).

---

## 6. State management and data flow

The existing Zustand stores (`searchStore`, `libraryStore`, `detailStore`) are kept but reshaped:

- **`searchStore`** — owns the input state (`query`, `mode` derived from query shape, `results`, `loading`, `webResults`). Drops the explicit mode-toggle state since mode is now derived.
- **`libraryStore`** — keeps `totalImages`, `collections`, `watchedFolders`, ingest progress. Used by ⌘K palette and header count.
- **`detailStore`** — keeps `openImageId`, `prevId`, `nextId` for keyboard navigation; loads palette / reverse-prompt / similar lazily.

No new store is added. Existing API client (`frontend/src/api/`) is reused without changes.

---

## 7. File structure changes

The existing component tree is reshaped — most files survive but several are deleted as their concepts no longer exist.

**Deleted**
- `components/layout/Sidebar.tsx` — no sidebar.
- `components/search/ModeToggle.tsx` — mode is now auto-detected.
- `components/search/ColorPicker.tsx` — color search is a paste-hex behavior on the main input.
- `components/collections/CreateCollection.tsx`, `CollectionList.tsx` — collection management moves into ⌘K.
- `components/common/EmptyState.tsx` — the empty state is now the hero search itself, owned by `AppShell`.

**Reshaped**
- `components/layout/AppShell.tsx` — becomes a two-state surface (empty vs results) instead of a three-pane shell.
- `components/search/SearchBar.tsx` — becomes the smart input. Owns paste/drop detection and `#tag` autocomplete.
- `components/grid/MasonryGrid.tsx` — same masonry logic, restyled to the warm-paper grid.
- `components/grid/ImageCard.tsx` — restyled (3px radius, no hover overlay chrome — hover only changes cursor).
- `components/grid/WebResultCard.tsx` — kept; only renders inside the local-empty fallback band.
- `components/detail/ImageDetail.tsx` — restructured per § 4.2 (left image, right meta+palette+prompt+tags, bottom similar).
- `components/detail/PaletteDisplay.tsx`, `ReversePrompt.tsx`, `SimilarImages.tsx` — minor restyling to match warm-paper tokens.
- `components/ingest/DropZone.tsx` — becomes invisible (full-page drop target with cursor-only feedback).
- `components/ingest/IngestProgress.tsx` — becomes the bottom toast strip.

**New**
- `components/command/CommandPalette.tsx` — ⌘K surface and command registry.
- `components/search/TagAutocomplete.tsx` — inline `#tag` autocomplete dropdown.
- `styles/tokens.css` — design tokens (palette, type, rules) extracted from `global.css`.

`global.css` is rewritten to apply the warm-paper tokens, replace the dark-mode CSS variables, and update the scrollbar styling to match.

---

## 8. Accessibility and keyboard

- All interactive elements reachable by keyboard. `Tab` order: search input → first result → … → ⌘K trigger.
- Search input has `aria-label="Search by feeling"`. Results region has `role="region" aria-live="polite"` so screen readers announce result count changes.
- Detail overlay traps focus; `Escape` closes; `←` / `→` navigate.
- Color contrast: ink (`#3d2f24`) on cream (`#faf3e7`) is `~10.4:1` (passes AAA for body text). Faint brown (`#a89070`) on cream is `~3.0:1` — used only for ≥10px mono labels (passes AA large only). **All semantic content** (queries, results, prompts) uses ink or ink-soft. Faint brown is decorative metadata only.

---

## 9. Out of scope

- Backend changes. All endpoints in `src/afterimage/server/` are unchanged.
- Authentication, multi-user, sharing.
- Mobile app. Responsive breakpoints (3-col tablet, 2-col mobile) are nice-to-have but the primary target is desktop.
- Theme switching (dark mode). Warm Paper is the only theme.
- The browser extension (`browser-extension/`). Out of scope for this redesign.

---

## 10. Acceptance criteria

The redesign is done when:

1. Opening the app on an empty library shows the centered hero search with the "drop images anywhere to begin" prompt.
2. Opening the app on a populated library shows the centered hero search with the `what does it feel like?` prompt and image count in the header.
3. Typing text + `Enter` issues a `/search/text` call and renders results in a 5-column uneven masonry on desktop.
4. Pasting `#aabbcc` into the input issues a `/search/color` call.
5. Dropping an image file on a focused input issues `/search/similar`; dropping on the page background issues `/ingest` and shows a bottom progress strip.
6. Typing `#` shows an autocomplete of existing collections; selecting one filters the current query.
7. Clicking a thumbnail opens the detail overlay with metadata, palette, reverse prompt, tag pills, and a similar-images strip.
8. `⌘K` opens the command palette; "Watch folder…", "Create collection…", "Export selected as ZIP" all work.
9. A query with zero local results shows the `NO MATCHES LOCALLY — SEARCH THE WEB?` line, which on click reveals web results inline.
10. Visual review against § 2 (Warm Paper tokens) — no remaining dark-mode colors, no Tailwind defaults leaking through, all dividers and labels match the spec.
