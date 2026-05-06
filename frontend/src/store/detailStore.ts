import { create } from 'zustand';
import type { ImageDetail, ReversePromptResult, SearchResult } from '../api/types';
import { getImageDetail, getReversePrompt } from '../api/images';
import { searchSimilar } from '../api/search';

interface DetailStore {
  selectedImage: ImageDetail | null;
  similarImages: SearchResult[];
  reversePrompt: ReversePromptResult | null;
  isOpen: boolean;
  isLoadingPrompt: boolean;
  openDetail: (id: number) => Promise<void>;
  closeDetail: () => void;
  loadReversePrompt: (id: number, method?: string) => Promise<void>;
}

export const useDetailStore = create<DetailStore>((set) => ({
  selectedImage: null,
  similarImages: [],
  reversePrompt: null,
  isOpen: false,
  isLoadingPrompt: false,

  openDetail: async (id) => {
    set({ isOpen: true, selectedImage: null, similarImages: [], reversePrompt: null });
    const [detail, similar] = await Promise.all([
      getImageDetail(id),
      searchSimilar(id).catch(() => []),
    ]);
    set({ selectedImage: detail, similarImages: similar });
  },

  closeDetail: () => set({ isOpen: false, selectedImage: null, similarImages: [], reversePrompt: null }),

  loadReversePrompt: async (id, method = 'clip_interrogator') => {
    set({ isLoadingPrompt: true });
    try {
      const result = await getReversePrompt(id, method);
      set({ reversePrompt: result });
    } finally {
      set({ isLoadingPrompt: false });
    }
  },
}));
