import { useCallback, useState } from 'react';
import { Upload } from 'lucide-react';
import { uploadFiles } from '../../api/ingest';
import { useLibraryStore } from '../../store/libraryStore';
import { toast } from '../common/Toast';

export function DropZone() {
  const [isDragging, setIsDragging] = useState(false);
  const fetchImages = useLibraryStore((s) => s.fetchImages);
  const fetchStatus = useLibraryStore((s) => s.fetchStatus);

  const handleDrop = useCallback(
    async (e: React.DragEvent) => {
      e.preventDefault();
      setIsDragging(false);

      const files = Array.from(e.dataTransfer.files).filter((f) =>
        f.type.startsWith('image/')
      );

      if (files.length === 0) return;

      toast('info', `Ingesting ${files.length} image(s)...`);

      try {
        const result = await uploadFiles(files);
        toast('success', `Added ${result.length} image(s)`);
        fetchImages();
        fetchStatus();
      } catch {
        toast('error', 'Failed to ingest images');
      }
    },
    [fetchImages, fetchStatus]
  );

  return (
    <div
      className="fixed inset-0 z-30 pointer-events-none"
      onDragOver={(e) => {
        e.preventDefault();
        setIsDragging(true);
      }}
      onDragEnter={(e) => {
        e.preventDefault();
        setIsDragging(true);
      }}
      onDragLeave={(e) => {
        // Only hide if leaving the window
        if (e.relatedTarget === null) setIsDragging(false);
      }}
      onDrop={handleDrop}
      style={{ pointerEvents: isDragging ? 'all' : 'none' }}
    >
      {isDragging && (
        <div className="absolute inset-0 bg-[var(--accent)]/10 border-2 border-dashed border-[var(--accent)] flex items-center justify-center">
          <div className="text-center">
            <Upload size={48} className="mx-auto text-[var(--accent)] mb-3" />
            <p className="text-lg text-[var(--text-primary)]">Drop images to add to library</p>
          </div>
        </div>
      )}
    </div>
  );
}
