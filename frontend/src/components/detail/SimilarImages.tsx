import { thumbnailUrl } from '../../api/images';
import type { SearchResult } from '../../api/types';
import { useDetailStore } from '../../store/detailStore';

interface Props {
  results: SearchResult[];
}

export function SimilarImages({ results }: Props) {
  const openDetail = useDetailStore((s) => s.openDetail);

  if (results.length === 0) return null;

  return (
    <div>
      <h4 className="text-xs font-medium text-[var(--text-secondary)] mb-2">Similar Images</h4>
      <div className="flex gap-2 overflow-x-auto pb-2">
        {results.slice(0, 12).map((r) => (
          <button
            key={r.image.id}
            onClick={() => openDetail(r.image.id)}
            className="flex-shrink-0"
          >
            <img
              src={thumbnailUrl(r.image.thumbnail_path)}
              alt=""
              className="w-20 h-20 object-cover rounded-lg hover:ring-2 ring-[var(--accent)] transition-all"
            />
          </button>
        ))}
      </div>
    </div>
  );
}
