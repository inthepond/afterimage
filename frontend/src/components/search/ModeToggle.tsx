import { useSearchStore, type SearchMode } from '../../store/searchStore';
import { FolderOpen, Globe, Layers } from 'lucide-react';

const modes: { value: SearchMode; label: string; icon: typeof FolderOpen }[] = [
  { value: 'library', label: 'Library', icon: FolderOpen },
  { value: 'web', label: 'Web', icon: Globe },
  { value: 'mixed', label: 'Mixed', icon: Layers },
];

export function ModeToggle() {
  const mode = useSearchStore((s) => s.mode);
  const setMode = useSearchStore((s) => s.setMode);

  return (
    <div className="flex rounded-lg bg-[var(--bg-tertiary)] p-0.5 gap-0.5">
      {modes.map(({ value, label, icon: Icon }) => (
        <button
          key={value}
          onClick={() => setMode(value)}
          className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
            mode === value
              ? 'bg-[var(--accent)] text-white'
              : 'text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-hover)]'
          }`}
        >
          <Icon size={14} />
          {label}
        </button>
      ))}
    </div>
  );
}
