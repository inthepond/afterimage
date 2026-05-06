# Afterimage — A visual memory for creatives

> *"Same Energy, but for your own files — and the whole web too."*

Inspired by [same.energy](https://same.energy), the visual search engine by Jacob Jackson that finds images by artistic style and mood rather than keywords. Afterimage brings that same philosophy — search by *feeling*, not by filename — to your own personal reference library.

## The idea in one sentence

Afterimage is an open-source, local-first visual knowledge base that lets creatives search their personal reference library — and optionally the open web — by vibe, color, and visual similarity, not keywords.

## Why "Afterimage"

An *afterimage* is the visual impression that persists after you look away — a lingering trace of something you saw. That's exactly the creative experience this tool serves: you saw a texture, a color, a mood once, and the impression stayed with you. Afterimage helps you find it again.

- Poetic, memorable, rooted in a real visual phenomenon
- Directly describes the core function: the persistence of visual memory
- Feels creative, not corporate — at home in design studios and developer READMEs alike
- No conflicts with Microsoft Recall, Meta's Muse, or the SIFT algorithm
- Works in conversation: *"let me check Afterimage"*, *"I saved it in Afterimage"*

## The problem

Creatives — illustrators, designers, filmmakers, photographers, art directors — accumulate thousands of reference images across Downloads, Desktop, random folders, browser bookmarks, screenshots. When they need to find something, they can't describe it in words. They remember a *feeling*: warm, gritty, that golden light, that specific shade of teal.

Existing tools fail them:

- **Pinterest / mood boards** — great for discovery, useless for *your own* files
- **Notion / NotebookLM** — document-first; creatives think in images, not text
- **Eagle App** — closest thing, but paid and closed-source
- **PhotoPrism / Immich** — photo managers organized by date/location/face — a photographer's model, not a designer's
- **Same Energy** — perfect *philosophy* (search by vibe, not keywords), but it *only* searches the public web — you can't point it at your own files, and you can't save results into an organized library
- **TagStudio** — open-source file tagger, but no AI-powered search, no color/vibe search, still alpha

## Core philosophy

1. **Images are memories, not files.** You don't "organize" memories — you *recall* them by association.
2. **Search by feeling.** Type "warm melancholy dusk" or drag in a reference and find everything that *feels* the same.
3. **Zero-effort ingestion.** Drop things in. No tagging required. No folder structure. No setup ritual.
4. **Local and private by default.** Your visual brain stays on your machine. No cloud, no accounts, no subscriptions.
5. **The web is a toggle away.** When your own library isn't enough, flip a switch to search the open web for new inspiration — then save what you find directly into your library.
6. **Open source.** Your creative memory shouldn't be locked in a proprietary format.

## MVP feature set

### 1. Drop anything in
- Drag-and-drop or point at a folder
- Supports: images (jpg, png, webp, gif, tiff, psd, svg), video (extracts keyframes), PDFs (extracts pages as images), URLs (screenshots the page)
- Auto-watches specified folders for new files

### 2. Vibe search (powered by CLIP/SigLIP)
- Text-to-image: type a description, find matching images
  - `"moody blue neon alleyway"`
  - `"warm earthy minimalist"`
  - `"90s japanese graphic design"`
- Image-to-image: drag in a reference, find visually similar images in your library
- Works entirely offline — model runs locally

### 3. Web search toggle
The search bar has a toggle: **Library** ↔ **Web**. Same search box, same vibe-first philosophy, two sources.

**Library mode** (default):
- Searches your local files only
- Fully offline, fully private
- Results come from your FAISS index

**Web mode**:
- Searches the open web for visually similar images, powered by:
  - A self-hosted image index (crawled Creative Commons / public domain sources)
  - Or a pluggable backend (Same Energy API if available, Unsplash API, Wikimedia Commons, etc.)
  - Or a community-maintained shared index that users can opt into contributing to
- Results appear in the same masonry grid as local results
- One-click **"Save to library"** on any web result — downloads the image, embeds it, adds it to your local FAISS index instantly
- Source attribution preserved: original URL, author, license stored in metadata

**Mixed mode** (future):
- Show local and web results side by side, clearly separated
- "I have 3 images like this — here are 20 more from the web"

**How the toggle works in the UI**:
- A pill toggle in the search bar: `[ 📁 Library | 🌐 Web ]`
- Keyboard shortcut: `Cmd/Ctrl+Shift+W` to flip
- When in web mode, a subtle banner reminds you results are from the internet
- Saving a web image to your library is a single click or keyboard shortcut (`S`)

**Privacy guarantee**: Web mode is opt-in. No local data ever leaves your machine. The query (text or image embedding) is sent to the web search backend, but your library contents are never exposed.

### 4. Color search
- Every image gets its dominant palette auto-extracted (5 colors)
- Search by hex code, color name, or click a color wheel
- Find *"everything in dusty rose and slate"*
- Sort results by how dominant a color is in the image

### 5. Reverse prompt (nice-to-have in MVP)
- Select any image → generate a natural language description of its visual style
- Uses a local vision model (or CLIP interrogator) to extract:
  - Subject/composition description
  - Art style / aesthetic labels (e.g., "brutalist," "vaporwave," "film noir")
  - Technical qualities (lighting, depth of field, color grading)
  - Suggested prompts for Midjourney / Stable Diffusion / DALL-E
- Useful for: recreating a style you found, building a prompt vocabulary, understanding *why* you like something

### 5. Fluid collections
- Create overlapping, non-exclusive groupings (an image can live in many collections)
- Smart collections: auto-populated by saved searches (e.g., "everything warm + architectural")
- No rigid folder hierarchy

### 6. Visual-first UI
- Grid/masonry browse as the primary view — images fill the screen
- No sidebars, no file trees, no metadata panels by default
- Hover to see palette + tags
- Click to see detail view + reverse prompt + similar images

## Architecture (MVP)

```
┌──────────────────────────────────────────────────────────┐
│                      Afterimage UI                       │
│                  (local web app, React)                   │
│                                                          │
│   ┌────────────────────────────────┐  ┌──────────────┐   │
│   │  Search bar                    │  │  Collections │   │
│   │  [ 📁 Library | 🌐 Web ]      │  │  sidebar     │   │
│   └────────────────────────────────┘  └──────────────┘   │
│   ┌──────────────────────────────────────────────────┐   │
│   │  Results grid (masonry)                          │   │
│   │  Local results | Web results | Mixed             │   │
│   └──────────────────────────────────────────────────┘   │
└──────────────────────┬───────────────────────────────────┘
                       │ HTTP API
┌──────────────────────▼───────────────────────────────────┐
│                  Afterimage Server                        │
│                 (Python / FastAPI)                        │
│                                                          │
│   ┌──────────────────────────────────────────────────┐   │
│   │              Search Router                       │   │
│   │    routes queries to local index OR web backend  │   │
│   └──────────┬───────────────────┬───────────────────┘   │
│              │                   │                        │
│   ┌──────────▼──────────┐  ┌────▼────────────────────┐   │
│   │   LOCAL PATH        │  │   WEB PATH              │   │
│   │                     │  │                          │   │
│   │  Embedding engine   │  │  Web search providers    │   │
│   │  (CLIP / SigLIP)    │  │  ┌────────────────────┐  │   │
│   │                     │  │  │ Unsplash API       │  │   │
│   │  Vector store       │  │  │ Wikimedia Commons  │  │   │
│   │  (FAISS / hnswlib)  │  │  │ Pixabay API        │  │   │
│   │                     │  │  │ Self-hosted index   │  │   │
│   │  Color extractor    │  │  │ (crawled CC images) │  │   │
│   │  (colorthief)       │  │  └────────────────────┘  │   │
│   │                     │  │                          │   │
│   │  Metadata DB        │  │  Result cache (SQLite)   │   │
│   │  (SQLite)           │  │                          │   │
│   └─────────────────────┘  └──────────────────────────┘   │
│                                                          │
│   ┌──────────────────────┐  ┌─────────────────────────┐  │
│   │   Reverse prompt     │  │  File watcher           │  │
│   │   (CLIP interrogator │  │  (watchdog)             │  │
│   │    or local VLM)     │  │                         │  │
│   └──────────────────────┘  └─────────────────────────┘  │
└──────────────────────────────────────────────────────────┘
```

### Tech stack

| Component | Choice | Why |
|-----------|--------|-----|
| Embedding model | SigLIP (via `open_clip`) or CLIP ViT-L/14 | Best balance of quality and speed for local use. SigLIP-2 is newer and stronger on aesthetic understanding. |
| Vector search | FAISS (flat index for <100K images, IVF for larger) | Fast, proven, no server needed. Single file index. |
| Color extraction | `colorthief` or custom k-means on LAB space | Extract 5 dominant colors per image. Store as LAB for perceptual distance. |
| Reverse prompt | CLIP Interrogator or local VLM (e.g., moondream, llava) | CLIP interrogator for tags; small VLM for natural language descriptions. |
| Web search providers | Pluggable: Unsplash API, Wikimedia Commons API, Pixabay, self-hosted CLIP index | Multiple free/open APIs with CC-licensed images. Provider interface makes it easy to add more. |
| Web result cache | SQLite (separate table) | Cache web results locally to avoid re-fetching. Also stores attribution metadata. |
| Metadata DB | SQLite | File paths, palettes, collections, user tags, web image sources. Single file. |
| Backend | Python + FastAPI | Ecosystem alignment with ML libs. Simple async API. |
| Frontend | React + Vite | Fast dev, good image handling, masonry grid libs available. |
| File watching | `watchdog` | Cross-platform folder monitoring. |

### Data flow

1. **Ingest**: User drops image → generate thumbnail → extract CLIP embedding → extract color palette → (optional) run reverse prompt → store all in SQLite + FAISS index
2. **Local text search**: Query text → CLIP text encoder → cosine similarity against FAISS → return ranked results
3. **Local image search**: Query image → CLIP image encoder → cosine similarity against FAISS → return ranked results
4. **Web text search**: Query text → CLIP text encoder → send embedding to web search provider(s) → return ranked results with source attribution
5. **Web image search**: Query image → CLIP image encoder → send embedding to web search provider(s) → return visually similar results from the web
6. **Save from web**: User clicks save on a web result → download image → run full local ingest pipeline → image is now in your library, searchable offline forever
7. **Color search**: Query color(s) → compute LAB distance against stored palettes → return ranked results
8. **Reverse prompt**: Select image (local or web) → run CLIP interrogator → return style tags + natural language description + suggested AI prompt

### Web search provider interface

Web search is pluggable — providers implement a simple interface:

```python
class WebSearchProvider:
    """Base class for web image search providers."""

    def search_by_text(self, query: str, limit: int = 50) -> list[WebResult]:
        """Search by natural language description."""
        ...

    def search_by_embedding(self, embedding: np.ndarray, limit: int = 50) -> list[WebResult]:
        """Search by CLIP/SigLIP embedding vector."""
        ...

@dataclass
class WebResult:
    image_url: str          # direct link to image
    thumbnail_url: str      # smaller preview
    source_url: str         # page where the image lives
    author: str | None      # creator attribution
    license: str | None     # e.g. "CC-BY-4.0", "Unsplash License"
    provider: str           # e.g. "unsplash", "wikimedia"
    score: float            # relevance score (0-1)
```

**Bundled providers** (v0.4):
- **Unsplash** — high-quality photos, free API, requires attribution
- **Wikimedia Commons** — massive public domain / CC collection
- **Pixabay** — free stock images, CC0 license
- **Self-hosted CLIP index** — for power users who want to crawl and index their own image sources

**Community providers** (future):
- Users can write and share custom providers (e.g., ArtStation scraper, Behance, specific museum archives)
- Provider plugins are just Python files dropped into a `providers/` directory

## Milestones

### v0.1 — "It works on my machine"
- CLI: `afterimage init ~/references` to create a library
- CLI: `afterimage add <file_or_folder>` to ingest
- CLI: `afterimage search "moody blue neon"` to text-search
- CLI: `afterimage similar <image_path>` to find similar
- Basic web UI: masonry grid + search bar
- SQLite + FAISS storage

### v0.2 — "Daily driver"
- Color palette extraction + color search
- Folder watching (auto-ingest new files)
- Collections (create, add to, smart collections)
- Drag-and-drop ingestion in the UI
- Image-to-image search in the UI

### v0.3 — "Show it off"
- Reverse prompt generation
- Export collection as mood board (HTML or PDF)
- Browser extension: right-click any image → "Save to Afterimage"
- Bulk import from Eagle / Pinterest export

### v0.4 — "Open the web"
- Web search toggle in the UI (Library ↔ Web)
- Unsplash + Wikimedia Commons + Pixabay providers bundled
- One-click "Save to library" from web results
- Source attribution preserved on saved web images
- Web result caching (don't re-fetch the same query)
- Mixed mode: local + web results side by side

### v1.0 — "Ready for real creatives"
- Performance: handle 100K+ images smoothly
- Plugin system (custom embedding models, custom extractors, custom web providers)
- Multi-library support
- Keyboard-driven workflow
- Community-contributed smart collection templates
- Community-contributed web search providers

## Non-goals (for now)

- Running a public web index (we provide the *client*, not the crawl infrastructure — use existing APIs or self-host)
- Collaboration / sharing features
- Image editing or manipulation
- AI image generation (Afterimage *finds* references, it doesn't *make* images)
- Mobile app

## Prior art and inspiration

| Project | What we take from it | What we do differently |
|---------|---------------------|----------------------|
| Same Energy | Vibe-based visual search philosophy, web-scale discovery | Add a persistent local library; toggle between your files and the web in one interface |
| Eagle App | Feature set for creative asset management | Open source, AI-native search from day one, web search built in |
| TagStudio | Open-source, tag-based, local-first ethos | Visual-first (not file-first), AI-powered search, web discovery |
| Hydrus Network | Powerful booru-style tagging | Much simpler UX, designed for working creatives |
| PureRef | Lightweight artist reference viewer | Persistent knowledge base, not a session canvas |
| CLIP Interrogator | Reverse-engineering image prompts | Integrated into the afterimage workflow, not standalone |


## Open questions

1. **Model size vs. speed tradeoff**: SigLIP base (400MB) vs. large (2GB)? Should we default to base and let power users upgrade? Yes
2. **Video support depth**: Just keyframe extraction, or full scene-change detection? Optional
3. **Reverse prompt model**: CLIP interrogator (fast, tag-based) vs. local VLM like moondream (slower, more natural language)? Or both? Optional
4. **License**: MIT for maximum adoption, or AGPL to keep forks open? MIT
5. **Packaging**: Single binary (PyInstaller)? Docker? Homebrew? All of the above? PyPi
6. **Web search default providers**: Which free APIs to bundle? Unsplash has rate limits (50 req/hr on free tier). Should we prioritize CC-licensed sources only? All free APIs
7. **Community index**: Should we build a shared, opt-in CLIP index that users can contribute their public-domain images to? Could become Afterimage's own "Same Energy" over time. Yes
8. **Web search embedding compatibility**: Do we send raw CLIP embeddings to providers, or re-encode queries per provider? Different APIs may expect different formats. Whichever that's most compatible.

---

*Afterimage: the image that stays with you.*