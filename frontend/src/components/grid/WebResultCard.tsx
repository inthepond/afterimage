import { useState } from 'react';
import { Download, ExternalLink } from 'lucide-react';
import type { WebResult } from '../../api/types';
import { saveWebImage } from '../../api/search';
import { toast } from '../common/Toast';

interface Props {
  result: WebResult;
  onSaved?: () => void;
}

export function WebResultCard({ result, onSaved }: Props) {
  const [loaded, setLoaded] = useState(false);
  const [saving, setSaving] = useState(false);

  const handleSave = async (e: React.MouseEvent) => {
    e.stopPropagation();
    setSaving(true);
    try {
      await saveWebImage({
        image_url: result.image_url,
        source_url: result.source_url,
        author: result.author,
        license: result.license,
        provider: result.provider,
      });
      toast('success', 'Saved to library');
      onSaved?.();
    } catch {
      toast('error', 'Failed to save image');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="group relative rounded-lg overflow-hidden bg-[var(--bg-tertiary)]">
      <img
        src={result.thumbnail_url}
        alt=""
        loading="lazy"
        onLoad={() => setLoaded(true)}
        className={`w-full block transition-opacity duration-300 ${loaded ? 'opacity-100' : 'opacity-0'}`}
      />

      {/* Web badge */}
      <div className="absolute top-2 left-2">
        <span className="text-[10px] text-white/90 bg-blue-500/80 px-1.5 py-0.5 rounded font-medium">
          {result.provider}
        </span>
      </div>

      {/* Hover overlay */}
      <div className="absolute inset-0 bg-black/0 group-hover:bg-black/40 transition-colors flex items-end">
        <div className="w-full p-2 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-between">
          <div className="text-[10px] text-white/70 truncate flex-1">
            {result.author && <span>by {result.author}</span>}
          </div>
          <div className="flex gap-1">
            <a
              href={result.source_url}
              target="_blank"
              rel="noopener noreferrer"
              onClick={(e) => e.stopPropagation()}
              className="p-1.5 rounded-md bg-black/50 text-white hover:bg-black/70 transition-colors"
              title="Open source"
            >
              <ExternalLink size={14} />
            </a>
            <button
              onClick={handleSave}
              disabled={saving}
              className="p-1.5 rounded-md bg-[var(--accent)]/80 text-white hover:bg-[var(--accent)] transition-colors disabled:opacity-50"
              title="Save to library (S)"
            >
              <Download size={14} />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
