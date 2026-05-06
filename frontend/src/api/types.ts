export interface ImageRecord {
  id: number;
  path: string;
  hash: string;
  thumbnail_path: string;
  width: number | null;
  height: number | null;
  format: string | null;
  file_size: number | null;
  source: string;
  source_url: string | null;
  source_author: string | null;
  source_license: string | null;
  source_provider: string | null;
  faiss_id: number | null;
  created_at: string | null;
  updated_at: string | null;
}

export interface SearchResult {
  image: ImageRecord;
  score: number;
}

export interface PaletteColor {
  hex: string;
  r: number;
  g: number;
  b: number;
  l: number;
  a_star: number;
  b_star: number;
  position: number;
  percentage: number | null;
}

export interface Collection {
  id: number;
  name: string;
  description: string | null;
  type: string;
  query_json: string | null;
  image_count: number;
  cover_thumbnail: string | null;
  created_at: string | null;
  updated_at: string | null;
}

export interface ReversePromptResult {
  image_id: number;
  method: string;
  description: string | null;
  style_tags: string[];
  prompt_suggestion: string | null;
}

export interface WebResult {
  image_url: string;
  thumbnail_url: string;
  source_url: string;
  author: string | null;
  license: string | null;
  provider: string;
  score: number;
}

export interface LibraryStatus {
  image_count: number;
  index_size_mb: number;
  model_name: string;
  library_root: string;
  collections_count: number;
  watch_paths_count: number;
}

export interface ImageDetail {
  image: ImageRecord;
  palette: PaletteColor[];
  collections: number[];
}
