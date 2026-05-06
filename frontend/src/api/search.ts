import api from './client';
import type { SearchResult, WebResult } from './types';

export async function searchText(query: string, limit = 50): Promise<SearchResult[]> {
  const { data } = await api.post('/search', { query, limit });
  return data.results;
}

export async function searchSimilar(imageId: number, limit = 20): Promise<SearchResult[]> {
  const { data } = await api.post('/search/similar', { image_id: imageId, limit });
  return data.results;
}

export async function searchByImage(file: File, limit = 50): Promise<SearchResult[]> {
  const form = new FormData();
  form.append('file', file);
  const { data } = await api.post(`/search/image?limit=${limit}`, form);
  return data.results;
}

export async function searchByColor(colors: string[], limit = 50): Promise<SearchResult[]> {
  const { data } = await api.post('/search/color', { colors, limit });
  return data.results;
}

export async function webSearch(query: string, providers?: string[], limit = 50): Promise<WebResult[]> {
  const { data } = await api.post('/web-search', { query, providers, limit });
  return data.results;
}

export async function saveWebImage(params: {
  image_url: string;
  source_url: string;
  author?: string | null;
  license?: string | null;
  provider?: string | null;
}) {
  const { data } = await api.post('/web-search/save', params);
  return data.image;
}

export async function getWebProviders() {
  const { data } = await api.get('/web-search/providers');
  return data.providers as { name: string; enabled: boolean; has_api_key: boolean }[];
}
