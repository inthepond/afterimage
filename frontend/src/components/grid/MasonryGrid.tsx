import { useSearchStore } from '../../store/searchStore';
import { useLibraryStore } from '../../store/libraryStore';
import { ImageCard } from './ImageCard';
import { WebResultCard } from './WebResultCard';
import { EmptyState } from '../common/EmptyState';
import { LoadingSpinner } from '../common/LoadingSpinner';

export function MasonryGrid() {
  const results = useSearchStore((s) => s.results);
  const webResults = useSearchStore((s) => s.webResults);
  const query = useSearchStore((s) => s.query);
  const mode = useSearchStore((s) => s.mode);
  const isLoading = useSearchStore((s) => s.isLoading);
  const colorFilters = useSearchStore((s) => s.colorFilters);
  const images = useLibraryStore((s) => s.images);

  const hasSearch = query || colorFilters.length > 0;

  // Show search results or browse mode
  const displayImages = hasSearch ? results.map((r) => r.image) : images;
  const displayScores = hasSearch ? Object.fromEntries(results.map((r) => [r.image.id, r.score])) : {};

  const showWeb = (mode === 'web' || mode === 'mixed') && webResults.length > 0;
  const showLocal = mode !== 'web';

  if (isLoading && displayImages.length === 0 && webResults.length === 0) {
    return (
      <div className="flex items-center justify-center py-32">
        <LoadingSpinner size={32} />
      </div>
    );
  }

  if (!hasSearch && displayImages.length === 0) {
    return <EmptyState />;
  }

  if (hasSearch && displayImages.length === 0 && webResults.length === 0) {
    return <EmptyState message="No results found" />;
  }

  return (
    <div className="p-4">
      {/* Mixed mode: web results section */}
      {showWeb && showLocal && (
        <div className="mb-6">
          <h3 className="text-sm font-medium text-[var(--text-secondary)] mb-3 flex items-center gap-2">
            <span className="inline-block w-2 h-2 rounded-full bg-blue-400" />
            Web Results ({webResults.length})
          </h3>
          <div className="columns-2 sm:columns-3 md:columns-4 lg:columns-5 xl:columns-6 gap-3">
            {webResults.map((result, i) => (
              <div key={`web-${i}`} className="mb-3 break-inside-avoid">
                <WebResultCard result={result} />
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Web-only mode */}
      {mode === 'web' && webResults.length > 0 && (
        <div className="columns-2 sm:columns-3 md:columns-4 lg:columns-5 xl:columns-6 gap-3">
          {webResults.map((result, i) => (
            <div key={`web-${i}`} className="mb-3 break-inside-avoid">
              <WebResultCard result={result} />
            </div>
          ))}
        </div>
      )}

      {/* Local results */}
      {showLocal && displayImages.length > 0 && (
        <>
          {showWeb && (
            <h3 className="text-sm font-medium text-[var(--text-secondary)] mb-3 flex items-center gap-2">
              <span className="inline-block w-2 h-2 rounded-full bg-green-400" />
              Library Results ({displayImages.length})
            </h3>
          )}
          <div className="columns-2 sm:columns-3 md:columns-4 lg:columns-5 xl:columns-6 gap-3">
            {displayImages.map((image) => (
              <div key={image.id} className="mb-3 break-inside-avoid">
                <ImageCard
                  image={image}
                  score={displayScores[image.id]}
                />
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
