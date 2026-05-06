import { SearchBar } from '../search/SearchBar';
import { MasonryGrid } from '../grid/MasonryGrid';
import { ImageDetail } from '../detail/ImageDetail';
import { Sidebar } from './Sidebar';
import { DropZone } from '../ingest/DropZone';
import { IngestProgress } from '../ingest/IngestProgress';
import { ToastContainer } from '../common/Toast';

export function AppShell() {
  return (
    <div className="h-full flex flex-col">
      <SearchBar />
      <div className="flex-1 flex overflow-hidden">
        <Sidebar />
        <main className="flex-1 overflow-y-auto">
          <MasonryGrid />
        </main>
      </div>
      <ImageDetail />
      <DropZone />
      <IngestProgress />
      <ToastContainer />
    </div>
  );
}
