import { useEffect, useState } from 'react';
import { CheckCircle, XCircle, Info } from 'lucide-react';

interface ToastMessage {
  id: string;
  type: 'success' | 'error' | 'info';
  message: string;
}

let addToastFn: ((msg: Omit<ToastMessage, 'id'>) => void) | null = null;

export function toast(type: ToastMessage['type'], message: string) {
  addToastFn?.({ type, message });
}

export function ToastContainer() {
  const [toasts, setToasts] = useState<ToastMessage[]>([]);

  useEffect(() => {
    addToastFn = (msg) => {
      const id = Math.random().toString(36).slice(2);
      setToasts((prev) => [...prev, { ...msg, id }]);
      setTimeout(() => {
        setToasts((prev) => prev.filter((t) => t.id !== id));
      }, 3000);
    };
    return () => { addToastFn = null; };
  }, []);

  const icons = { success: CheckCircle, error: XCircle, info: Info };
  const colors = { success: 'text-green-400', error: 'text-red-400', info: 'text-blue-400' };

  return (
    <div className="fixed bottom-4 right-4 z-50 flex flex-col gap-2">
      {toasts.map((t) => {
        const Icon = icons[t.type];
        return (
          <div
            key={t.id}
            className="flex items-center gap-2 px-4 py-3 rounded-lg bg-[var(--bg-tertiary)] border border-[var(--border)] shadow-lg animate-in slide-in-from-right"
          >
            <Icon size={18} className={colors[t.type]} />
            <span className="text-sm">{t.message}</span>
          </div>
        );
      })}
    </div>
  );
}
