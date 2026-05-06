import { X, Trash2, ExternalLink, FolderPlus } from 'lucide-react';
import { useDetailStore } from '../../store/detailStore';
import { fullImageUrl } from '../../api/images';
import { deleteImage } from '../../api/images';
import { PaletteDisplay } from './PaletteDisplay';
import { SimilarImages } from './SimilarImages';
import { ReversePrompt } from './ReversePrompt';
import { LoadingSpinner } from '../common/LoadingSpinner';
import { toast } from '../common/Toast';
import { useLibraryStore } from '../../store/libraryStore';
import { useState } from 'react';
import { addToCollection } from '../../api/collections';

export function ImageDetail() {
  const { selectedImage, similarImages, isOpen, closeDetail } = useDetailStore();
  const collections = useLibraryStore((s) => s.collections);
  const fetchImages = useLibraryStore((s) => s.fetchImages);
  const [showCollections, setShowCollections] = useState(false);

  if (!isOpen) return null;

  const handleDelete = async () => {
    if (!selectedImage) return;
    if (!confirm('Remove this image from your library?')) return;
    try {
      await deleteImage(selectedImage.image.id);
      toast('success', 'Image removed from library');
      closeDetail();
      fetchImages();
    } catch {
      toast('error', 'Failed to delete image');
    }
  };

  const handleAddToCollection = async (collectionId: number) => {
    if (!selectedImage) return;
    try {
      await addToCollection(collectionId, [selectedImage.image.id]);
      toast('success', 'Added to collection');
      setShowCollections(false);
    } catch {
      toast('error', 'Failed to add to collection');
    }
  };

  return (
    <div
      className="fixed inset-0 z-40 bg-black/80 flex items-center justify-center p-4"
      onClick={closeDetail}
    >
      <div
        className="relative bg-[var(--bg-secondary)] rounded-2xl max-w-6xl w-full max-h-[90vh] overflow-hidden flex"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Close button */}
        <button
          onClick={closeDetail}
          className="absolute top-4 right-4 z-10 p-2 rounded-full bg-black/50 text-white hover:bg-black/70 transition-colors"
        >
          <X size={20} />
        </button>

        {!selectedImage ? (
          <div className="flex items-center justify-center w-full py-32">
            <LoadingSpinner size={32} />
          </div>
        ) : (
          <>
            {/* Image */}
            <div className="flex-1 min-w-0 bg-black flex items-center justify-center">
              <img
                src={fullImageUrl(selectedImage.image.id)}
                alt=""
                className="max-w-full max-h-[90vh] object-contain"
              />
            </div>

            {/* Sidebar */}
            <div className="w-80 flex-shrink-0 overflow-y-auto p-5 space-y-5 border-l border-[var(--border)]">
              {/* File info */}
              <div>
                <h3 className="text-sm font-medium mb-2 truncate">{selectedImage.image.path.split('/').pop()}</h3>
                <div className="text-xs text-[var(--text-muted)] space-y-1">
                  {selectedImage.image.width && selectedImage.image.height && (
                    <p>{selectedImage.image.width} x {selectedImage.image.height}</p>
                  )}
                  {selectedImage.image.format && <p>{selectedImage.image.format}</p>}
                  {selectedImage.image.file_size && (
                    <p>{(selectedImage.image.file_size / 1024).toFixed(0)} KB</p>
                  )}
                </div>
              </div>

              {/* Source attribution (web images) */}
              {selectedImage.image.source === 'web' && (
                <div className="p-3 rounded-lg bg-blue-500/10 border border-blue-500/20">
                  <p className="text-xs text-blue-300 mb-1">From the web</p>
                  {selectedImage.image.source_author && (
                    <p className="text-xs text-[var(--text-secondary)]">by {selectedImage.image.source_author}</p>
                  )}
                  {selectedImage.image.source_license && (
                    <p className="text-xs text-[var(--text-muted)]">{selectedImage.image.source_license}</p>
                  )}
                  {selectedImage.image.source_url && (
                    <a
                      href={selectedImage.image.source_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-xs text-[var(--accent)] flex items-center gap-1 mt-1"
                    >
                      Source <ExternalLink size={10} />
                    </a>
                  )}
                </div>
              )}

              {/* Palette */}
              <PaletteDisplay palette={selectedImage.palette} />

              {/* Collections */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <h4 className="text-xs font-medium text-[var(--text-secondary)]">Collections</h4>
                  <button
                    onClick={() => setShowCollections(!showCollections)}
                    className="p-1 rounded hover:bg-[var(--bg-hover)]"
                  >
                    <FolderPlus size={14} className="text-[var(--text-muted)]" />
                  </button>
                </div>
                {showCollections && collections.length > 0 && (
                  <div className="space-y-1 mb-2">
                    {collections.map((c) => (
                      <button
                        key={c.id}
                        onClick={() => handleAddToCollection(c.id)}
                        className="w-full text-left text-xs px-2 py-1.5 rounded hover:bg-[var(--bg-hover)] text-[var(--text-secondary)]"
                      >
                        {c.name}
                      </button>
                    ))}
                  </div>
                )}
              </div>

              {/* Reverse prompt (v0.3) */}
              <ReversePrompt imageId={selectedImage.image.id} />

              {/* Similar images */}
              <SimilarImages results={similarImages} />

              {/* Actions */}
              <div className="pt-3 border-t border-[var(--border)]">
                <button
                  onClick={handleDelete}
                  className="flex items-center gap-2 text-xs text-red-400 hover:text-red-300 transition-colors"
                >
                  <Trash2 size={14} />
                  Remove from library
                </button>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
