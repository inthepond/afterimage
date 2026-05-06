import type { PaletteColor } from '../../api/types';
import { useSearchStore } from '../../store/searchStore';

interface Props {
  palette: PaletteColor[];
}

export function PaletteDisplay({ palette }: Props) {
  const addColorFilter = useSearchStore((s) => s.addColorFilter);

  if (palette.length === 0) return null;

  return (
    <div>
      <h4 className="text-xs font-medium text-[var(--text-secondary)] mb-2">Palette</h4>
      <div className="flex gap-2">
        {palette.map((color) => (
          <button
            key={color.position}
            onClick={() => addColorFilter(color.hex)}
            className="group relative"
            title={`${color.hex} — click to search`}
          >
            <div
              className="w-10 h-10 rounded-lg border border-[var(--border)] group-hover:scale-110 transition-transform"
              style={{ backgroundColor: color.hex }}
            />
            <span className="absolute -bottom-5 left-1/2 -translate-x-1/2 text-[9px] text-[var(--text-muted)] opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap">
              {color.hex}
            </span>
          </button>
        ))}
      </div>
    </div>
  );
}
