import { useState } from 'react';
import { CollectionList } from '../collections/CollectionList';
import { CreateCollection } from '../collections/CreateCollection';

export function Sidebar() {
  const [selectedCollection, setSelectedCollection] = useState<number | null>(null);

  return (
    <aside
      data-sidebar
      className="hidden w-64 flex-shrink-0 bg-[var(--bg-secondary)] border-r border-[var(--border)] overflow-y-auto"
    >
      <div className="p-3">
        <h2 className="text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider mb-3 px-3">
          Collections
        </h2>
        <CollectionList onSelect={setSelectedCollection} selectedId={selectedCollection} />
        <div className="mt-2">
          <CreateCollection />
        </div>
      </div>
    </aside>
  );
}
