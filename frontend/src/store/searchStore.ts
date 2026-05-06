import { create } from 'zustand';
import type { SearchResult, WebResult } from '../api/types';
import { searchText, searchByColor, searchByImage, webSearch } from '../api/search';

export type SearchMode = 'library' | 'web' | 'mixed';

interface SearchStore {
  query: string;
  mode: SearchMode;
  results: SearchResult[];
  webResults: WebResult[];
  isLoading: boolean;
  colorFilters: string[];
  setQuery: (q: string) => void;
  setMode: (m: SearchMode) => void;
  addColorFilter: (hex: string) => void;
  removeColorFilter: (hex: string) => void;
  clearColorFilters: () => void;
  search: () => Promise<void>;
  searchWithImage: (file: File) => Promise<void>;
  clear: () => void;
}

export const useSearchStore = create<SearchStore>((set, get) => ({
  query: '',
  mode: 'library',
  results: [],
  webResults: [],
  isLoading: false,
  colorFilters: [],

  setQuery: (q) => set({ query: q }),
  setMode: (m) => set({ mode: m }),
  addColorFilter: (hex) => set((s) => ({
    colorFilters: s.colorFilters.includes(hex) ? s.colorFilters : [...s.colorFilters, hex],
  })),
  removeColorFilter: (hex) => set((s) => ({
    colorFilters: s.colorFilters.filter((c) => c !== hex),
  })),
  clearColorFilters: () => set({ colorFilters: [] }),

  search: async () => {
    const { query, mode, colorFilters } = get();
    if (!query && colorFilters.length === 0) {
      set({ results: [], webResults: [] });
      return;
    }

    set({ isLoading: true });
    try {
      if (mode === 'library' || mode === 'mixed') {
        let results: SearchResult[] = [];
        if (query && colorFilters.length > 0) {
          // Combine text and color search
          const [textRes, colorRes] = await Promise.all([
            searchText(query),
            searchByColor(colorFilters),
          ]);
          const colorIds = new Set(colorRes.map((r) => r.image.id));
          results = textRes.filter((r) => colorIds.has(r.image.id));
          if (results.length === 0) results = textRes;
        } else if (query) {
          results = await searchText(query);
        } else if (colorFilters.length > 0) {
          results = await searchByColor(colorFilters);
        }
        set({ results });
      }

      if (mode === 'web' || mode === 'mixed') {
        if (query) {
          const webResults = await webSearch(query);
          set({ webResults });
        } else {
          set({ webResults: [] });
        }
      }

      if (mode === 'library') set({ webResults: [] });
      if (mode === 'web') set({ results: [] });
    } finally {
      set({ isLoading: false });
    }
  },

  searchWithImage: async (file) => {
    set({ isLoading: true });
    try {
      const results = await searchByImage(file);
      set({ results, query: `[Image: ${file.name}]` });
    } finally {
      set({ isLoading: false });
    }
  },

  clear: () => set({ query: '', results: [], webResults: [], colorFilters: [] }),
}));
