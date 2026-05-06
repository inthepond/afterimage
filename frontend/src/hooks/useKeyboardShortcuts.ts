import { useEffect } from 'react';
import { useSearchStore } from '../store/searchStore';
import { useDetailStore } from '../store/detailStore';

export function useKeyboardShortcuts() {
  const setMode = useSearchStore((s) => s.setMode);
  const mode = useSearchStore((s) => s.mode);
  const closeDetail = useDetailStore((s) => s.closeDetail);
  const isDetailOpen = useDetailStore((s) => s.isOpen);

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      // Escape: close detail modal
      if (e.key === 'Escape' && isDetailOpen) {
        closeDetail();
        return;
      }

      // Cmd/Ctrl+K: focus search
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        const input = document.querySelector<HTMLInputElement>('[data-search-input]');
        input?.focus();
        return;
      }

      // Cmd/Ctrl+Shift+W: toggle Library/Web mode
      if ((e.metaKey || e.ctrlKey) && e.shiftKey && e.key === 'W') {
        e.preventDefault();
        setMode(mode === 'library' ? 'web' : mode === 'web' ? 'mixed' : 'library');
        return;
      }

      // Cmd/Ctrl+B: toggle sidebar
      if ((e.metaKey || e.ctrlKey) && e.key === 'b') {
        e.preventDefault();
        document.querySelector('[data-sidebar]')?.classList.toggle('hidden');
        return;
      }
    };

    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  }, [mode, setMode, closeDetail, isDetailOpen]);
}
