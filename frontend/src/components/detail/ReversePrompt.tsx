import { Sparkles, Copy } from 'lucide-react';
import { useDetailStore } from '../../store/detailStore';
import { LoadingSpinner } from '../common/LoadingSpinner';
import { toast } from '../common/Toast';

interface Props {
  imageId: number;
}

export function ReversePrompt({ imageId }: Props) {
  const reversePrompt = useDetailStore((s) => s.reversePrompt);
  const isLoading = useDetailStore((s) => s.isLoadingPrompt);
  const loadReversePrompt = useDetailStore((s) => s.loadReversePrompt);

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    toast('success', 'Copied to clipboard');
  };

  if (!reversePrompt && !isLoading) {
    return (
      <button
        onClick={() => loadReversePrompt(imageId)}
        className="flex items-center gap-2 px-3 py-2 rounded-lg bg-[var(--bg-tertiary)] text-[var(--text-secondary)] hover:text-[var(--text-primary)] text-sm transition-colors"
      >
        <Sparkles size={16} />
        Generate reverse prompt
      </button>
    );
  }

  if (isLoading) {
    return (
      <div className="flex items-center gap-2 text-sm text-[var(--text-muted)]">
        <LoadingSpinner size={16} />
        Analyzing image style...
      </div>
    );
  }

  if (!reversePrompt) return null;

  return (
    <div className="space-y-3">
      <h4 className="text-xs font-medium text-[var(--text-secondary)]">Reverse Prompt</h4>

      {reversePrompt.description && (
        <div className="relative group">
          <p className="text-sm text-[var(--text-primary)] bg-[var(--bg-tertiary)] p-3 rounded-lg">
            {reversePrompt.description}
          </p>
          <button
            onClick={() => copyToClipboard(reversePrompt.description!)}
            className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 p-1 rounded bg-[var(--bg-hover)]"
          >
            <Copy size={12} />
          </button>
        </div>
      )}

      {reversePrompt.style_tags.length > 0 && (
        <div className="flex flex-wrap gap-1.5">
          {reversePrompt.style_tags.map((tag) => (
            <span
              key={tag}
              className="text-xs px-2 py-0.5 rounded-full bg-[var(--bg-tertiary)] text-[var(--text-secondary)]"
            >
              {tag}
            </span>
          ))}
        </div>
      )}

      {reversePrompt.prompt_suggestion && (
        <div className="relative group">
          <p className="text-xs text-[var(--text-muted)] bg-[var(--bg-tertiary)] p-3 rounded-lg font-mono">
            {reversePrompt.prompt_suggestion}
          </p>
          <button
            onClick={() => copyToClipboard(reversePrompt.prompt_suggestion!)}
            className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 p-1 rounded bg-[var(--bg-hover)]"
            title="Copy prompt"
          >
            <Copy size={12} />
          </button>
        </div>
      )}
    </div>
  );
}
