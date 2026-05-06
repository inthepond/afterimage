import { useState } from 'react';
import { Search } from 'lucide-react';
import { thumbnailUrl } from '../../api/images';
import type { ImageRecord } from '../../api/types';
import { useDetailStore } from '../../store/detailStore';

interface Props {
  image: ImageRecord;
  score?: number;
  onFindSimilar?: (id: number) => void;
}

export function ImageCard({ image, score, onFindSimilar }: Props) {
  const [loaded, setLoaded] = useState(false);
  const openDetail = useDetailStore((s) => s.openDetail);

  return (
    <div
      className="group relative rounded-lg overflow-hidden bg-[var(--bg-tertiary)] cursor-pointer"
      onClick={() => openDetail(image.id)}
    >
      <img
        src={thumbnailUrl(image.thumbnail_path)}
        alt=""
        loading="lazy"
        onLoad={() => setLoaded(true)}
        className={`w-full block transition-opacity duration-300 ${loaded ? 'opacity-100' : 'opacity-0'}`}
        style={{
          aspectRatio: image.width && image.height ? `${image.width}/${image.height}` : undefined,
        }}
      />

      {/* Hover overlay */}
      <div className="absolute inset-0 bg-black/0 group-hover:bg-black/40 transition-colors flex items-end">
        <div className="w-full p-2 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-between">
          <div className="flex gap-1">
            {score !== undefined && (
              <span className="text-[10px] text-white/80 bg-black/50 px-1.5 py-0.5 rounded">
                {(score * 100).toFixed(0)}%
              </span>
            )}
          </div>
          <div className="flex gap-1">
            {onFindSimilar && (
              <button
                onClick={(e) => { e.stopPropagation(); onFindSimilar(image.id); }}
                className="p-1.5 rounded-md bg-black/50 text-white hover:bg-black/70 transition-colors"
                title="Find similar"
              >
                <Search size={14} />
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
