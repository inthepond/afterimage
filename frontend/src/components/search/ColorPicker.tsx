import { useState } from 'react';
import { HexColorPicker, HexColorInput } from 'react-colorful';
import { Palette, X } from 'lucide-react';
import { useSearchStore } from '../../store/searchStore';

export function ColorPicker() {
  const [isOpen, setIsOpen] = useState(false);
  const [color, setColor] = useState('#7c9cff');
  const colorFilters = useSearchStore((s) => s.colorFilters);
  const addColorFilter = useSearchStore((s) => s.addColorFilter);
  const removeColorFilter = useSearchStore((s) => s.removeColorFilter);

  return (
    <div className="relative">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-[var(--bg-tertiary)] text-[var(--text-secondary)] hover:text-[var(--text-primary)] transition-colors text-sm"
      >
        <Palette size={16} />
        Color
        {colorFilters.length > 0 && (
          <span className="bg-[var(--accent)] text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
            {colorFilters.length}
          </span>
        )}
      </button>

      {isOpen && (
        <div className="absolute top-full mt-2 right-0 z-50 p-4 rounded-xl bg-[var(--bg-secondary)] border border-[var(--border)] shadow-2xl">
          <HexColorPicker color={color} onChange={setColor} />
          <div className="flex gap-2 mt-3">
            <HexColorInput
              color={color}
              onChange={setColor}
              prefixed
              className="flex-1 px-2 py-1 text-sm rounded bg-[var(--bg-tertiary)] border border-[var(--border)] text-[var(--text-primary)]"
            />
            <button
              onClick={() => { addColorFilter(color); setIsOpen(false); }}
              className="px-3 py-1 rounded bg-[var(--accent)] text-white text-sm hover:bg-[var(--accent-hover)]"
            >
              Add
            </button>
          </div>
        </div>
      )}

      {colorFilters.length > 0 && (
        <div className="flex gap-1.5 mt-2">
          {colorFilters.map((hex) => (
            <button
              key={hex}
              onClick={() => removeColorFilter(hex)}
              className="group relative w-7 h-7 rounded-md border border-[var(--border)]"
              style={{ backgroundColor: hex }}
              title={`Remove ${hex}`}
            >
              <X size={12} className="absolute inset-0 m-auto opacity-0 group-hover:opacity-100 text-white drop-shadow-lg" />
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
