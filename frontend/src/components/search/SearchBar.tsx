import { useCallback, useRef, useState } from 'react';
import { Search, X, ImageIcon } from 'lucide-react';
import { useSearchStore } from '../../store/searchStore';
import { ModeToggle } from './ModeToggle';
import { ColorPicker } from './ColorPicker';
import { LoadingSpinner } from '../common/LoadingSpinner';

export function SearchBar() {
  const query = useSearchStore((s) => s.query);
  const setQuery = useSearchStore((s) => s.setQuery);
  const isLoading = useSearchStore((s) => s.isLoading);
  const searchWithImage = useSearchStore((s) => s.searchWithImage);
  const clear = useSearchStore((s) => s.clear);
  const [isDragging, setIsDragging] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setIsDragging(false);
      const file = e.dataTransfer.files[0];
      if (file && file.type.startsWith('image/')) {
        searchWithImage(file);
      }
    },
    [searchWithImage]
  );

  return (
    <div className="flex items-center gap-3 px-6 py-4 bg-[var(--bg-secondary)] border-b border-[var(--border)]">
      <div
        className={`flex-1 flex items-center gap-2 px-4 py-2.5 rounded-xl bg-[var(--bg-tertiary)] border transition-colors ${
          isDragging ? 'border-[var(--accent)] bg-[var(--accent)]/10' : 'border-transparent'
        }`}
        onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
      >
        {isLoading ? <LoadingSpinner size={18} /> : <Search size={18} className="text-[var(--text-muted)]" />}
        <input
          ref={inputRef}
          data-search-input
          type="text"
          placeholder={isDragging ? 'Drop image to search...' : 'Search by vibe, mood, description...'}
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          className="flex-1 bg-transparent outline-none text-[var(--text-primary)] placeholder:text-[var(--text-muted)]"
        />
        {isDragging && <ImageIcon size={18} className="text-[var(--accent)]" />}
        {query && (
          <button onClick={clear} className="text-[var(--text-muted)] hover:text-[var(--text-primary)]">
            <X size={18} />
          </button>
        )}
      </div>
      <ColorPicker />
      <ModeToggle />
    </div>
  );
}
