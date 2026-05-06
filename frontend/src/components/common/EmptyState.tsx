import { ImageIcon } from 'lucide-react';

export function EmptyState({ message = 'No images yet' }: { message?: string }) {
  return (
    <div className="flex flex-col items-center justify-center py-32 text-[var(--text-muted)]">
      <ImageIcon size={64} strokeWidth={1} />
      <p className="mt-4 text-lg">{message}</p>
      <p className="mt-2 text-sm">Drop images here or use the search bar</p>
    </div>
  );
}
