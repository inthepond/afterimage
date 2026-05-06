import { useLibraryStore } from '../../store/libraryStore';

export function IngestProgress() {
  const isIngesting = useLibraryStore((s) => s.isIngesting);
  const progress = useLibraryStore((s) => s.ingestProgress);

  if (!isIngesting || !progress) return null;

  const percent = progress.total > 0 ? Math.round((progress.processed / progress.total) * 100) : 0;

  return (
    <div className="fixed bottom-4 left-4 z-50 bg-[var(--bg-secondary)] border border-[var(--border)] rounded-lg px-4 py-3 shadow-lg">
      <p className="text-sm text-[var(--text-primary)] mb-1">
        Ingesting... {progress.processed}/{progress.total}
      </p>
      <div className="w-48 h-1.5 bg-[var(--bg-tertiary)] rounded-full overflow-hidden">
        <div
          className="h-full bg-[var(--accent)] rounded-full transition-all duration-300"
          style={{ width: `${percent}%` }}
        />
      </div>
    </div>
  );
}
