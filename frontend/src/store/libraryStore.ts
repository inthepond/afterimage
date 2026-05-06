import { create } from 'zustand';
import type { Collection, ImageRecord, LibraryStatus } from '../api/types';
import { getLibraryStatus } from '../api/ingest';
import { listCollections } from '../api/collections';
import { listImages } from '../api/images';

interface LibraryStore {
  status: LibraryStatus | null;
  images: ImageRecord[];
  totalImages: number;
  collections: Collection[];
  isIngesting: boolean;
  ingestProgress: { total: number; processed: number } | null;
  fetchStatus: () => Promise<void>;
  fetchImages: (limit?: number, offset?: number) => Promise<void>;
  fetchCollections: () => Promise<void>;
  setIngesting: (v: boolean) => void;
  setIngestProgress: (p: { total: number; processed: number } | null) => void;
}

export const useLibraryStore = create<LibraryStore>((set) => ({
  status: null,
  images: [],
  totalImages: 0,
  collections: [],
  isIngesting: false,
  ingestProgress: null,

  fetchStatus: async () => {
    try {
      const status = await getLibraryStatus();
      set({ status });
    } catch { /* server might not be ready */ }
  },

  fetchImages: async (limit = 50, offset = 0) => {
    const { images, total } = await listImages(limit, offset);
    set((s) => ({
      images: offset === 0 ? images : [...s.images, ...images],
      totalImages: total,
    }));
  },

  fetchCollections: async () => {
    const collections = await listCollections();
    set({ collections });
  },

  setIngesting: (v) => set({ isIngesting: v }),
  setIngestProgress: (p) => set({ ingestProgress: p }),
}));
