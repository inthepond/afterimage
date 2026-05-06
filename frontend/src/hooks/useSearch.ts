import { useEffect, useRef } from 'react';
import { useSearchStore } from '../store/searchStore';

export function useSearch() {
  const query = useSearchStore((s) => s.query);
  const colorFilters = useSearchStore((s) => s.colorFilters);
  const mode = useSearchStore((s) => s.mode);
  const search = useSearchStore((s) => s.search);
  const timerRef = useRef<ReturnType<typeof setTimeout>>(undefined);

  useEffect(() => {
    if (timerRef.current) clearTimeout(timerRef.current);
    timerRef.current = setTimeout(() => {
      search();
    }, 300);
    return () => {
      if (timerRef.current) clearTimeout(timerRef.current);
    };
  }, [query, colorFilters, mode, search]);
}
