import api from './client';
import type { ImageRecord } from './types';

export async function uploadFiles(files: File[]): Promise<ImageRecord[]> {
  const form = new FormData();
  files.forEach(f => form.append('files', f));
  const { data } = await api.post('/ingest/upload', form);
  return data.ingested;
}

export async function ingestFolder(path: string, recursive = true): Promise<string> {
  const { data } = await api.post('/ingest/folder', { path, recursive });
  return data.job_id;
}

export async function getIngestStatus(jobId: string): Promise<{ total: number; processed: number; errors: number; done: boolean }> {
  const { data } = await api.get(`/ingest/status/${jobId}`);
  return data;
}

export async function getLibraryStatus() {
  const { data } = await api.get('/library/status');
  return data;
}
