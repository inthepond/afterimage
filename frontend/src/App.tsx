import { useEffect } from 'react';
import { AppShell } from './components/layout/AppShell';
import { useLibraryStore } from './store/libraryStore';
import { useSearch } from './hooks/useSearch';
import { useKeyboardShortcuts } from './hooks/useKeyboardShortcuts';

function App() {
  const fetchStatus = useLibraryStore((s) => s.fetchStatus);
  const fetchImages = useLibraryStore((s) => s.fetchImages);
  const fetchCollections = useLibraryStore((s) => s.fetchCollections);

  useSearch();
  useKeyboardShortcuts();

  useEffect(() => {
    fetchStatus();
    fetchImages();
    fetchCollections();
  }, [fetchStatus, fetchImages, fetchCollections]);

  return <AppShell />;
}

export default App;
