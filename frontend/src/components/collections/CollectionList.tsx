import { FolderOpen, Trash2 } from 'lucide-react';
import { useLibraryStore } from '../../store/libraryStore';
import { thumbnailUrl } from '../../api/images';
import { deleteCollection } from '../../api/collections';
import { toast } from '../common/Toast';

interface Props {
  onSelect: (id: number) => void;
  selectedId: number | null;
}

export function CollectionList({ onSelect, selectedId }: Props) {
  const collections = useLibraryStore((s) => s.collections);
  const fetchCollections = useLibraryStore((s) => s.fetchCollections);

  const handleDelete = async (e: React.MouseEvent, id: number) => {
    e.stopPropagation();
    if (!confirm('Delete this collection?')) return;
    try {
      await deleteCollection(id);
      toast('success', 'Collection deleted');
      fetchCollections();
    } catch {
      toast('error', 'Failed to delete collection');
    }
  };

  if (collections.length === 0) {
    return (
      <div className="p-4 text-center text-sm text-[var(--text-muted)]">
        <FolderOpen size={24} className="mx-auto mb-2" />
        No collections yet
      </div>
    );
  }

  return (
    <div className="space-y-1">
      {collections.map((c) => (
        <button
          key={c.id}
          onClick={() => onSelect(c.id)}
          className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-colors ${
            selectedId === c.id ? 'bg-[var(--accent)]/20 text-[var(--accent)]' : 'hover:bg-[var(--bg-hover)] text-[var(--text-secondary)]'
          }`}
        >
          {c.cover_thumbnail ? (
            <img
              src={thumbnailUrl(c.cover_thumbnail)}
              alt=""
              className="w-8 h-8 rounded object-cover"
            />
          ) : (
            <div className="w-8 h-8 rounded bg-[var(--bg-tertiary)] flex items-center justify-center">
              <FolderOpen size={14} />
            </div>
          )}
          <div className="flex-1 min-w-0">
            <p className="text-sm truncate">{c.name}</p>
            <p className="text-xs text-[var(--text-muted)]">{c.image_count} images</p>
          </div>
          <button
            onClick={(e) => handleDelete(e, c.id)}
            className="opacity-0 group-hover:opacity-100 p-1 hover:text-red-400"
          >
            <Trash2 size={12} />
          </button>
        </button>
      ))}
    </div>
  );
}
