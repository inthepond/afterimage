import { useState } from 'react';
import { Plus, X } from 'lucide-react';
import { createCollection } from '../../api/collections';
import { useLibraryStore } from '../../store/libraryStore';
import { toast } from '../common/Toast';

export function CreateCollection() {
  const [isOpen, setIsOpen] = useState(false);
  const [name, setName] = useState('');
  const fetchCollections = useLibraryStore((s) => s.fetchCollections);

  const handleCreate = async () => {
    if (!name.trim()) return;
    try {
      await createCollection(name.trim());
      toast('success', `Created "${name.trim()}"`);
      setName('');
      setIsOpen(false);
      fetchCollections();
    } catch {
      toast('error', 'Failed to create collection');
    }
  };

  if (!isOpen) {
    return (
      <button
        onClick={() => setIsOpen(true)}
        className="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm text-[var(--text-muted)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-hover)] transition-colors"
      >
        <Plus size={16} />
        New collection
      </button>
    );
  }

  return (
    <div className="flex gap-2 px-3 py-2">
      <input
        type="text"
        value={name}
        onChange={(e) => setName(e.target.value)}
        onKeyDown={(e) => e.key === 'Enter' && handleCreate()}
        placeholder="Collection name"
        autoFocus
        className="flex-1 text-sm bg-[var(--bg-tertiary)] rounded px-2 py-1 outline-none border border-[var(--border)] focus:border-[var(--accent)] text-[var(--text-primary)]"
      />
      <button onClick={handleCreate} className="text-[var(--accent)]"><Plus size={16} /></button>
      <button onClick={() => setIsOpen(false)} className="text-[var(--text-muted)]"><X size={16} /></button>
    </div>
  );
}
