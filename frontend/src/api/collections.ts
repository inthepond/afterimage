import api from './client';
import type { Collection, ImageRecord } from './types';

export async function listCollections(): Promise<Collection[]> {
  const { data } = await api.get('/collections');
  return data.collections;
}

export async function createCollection(name: string, description?: string, type = 'manual', queryJson?: string): Promise<Collection> {
  const { data } = await api.post('/collections', { name, description, type, query_json: queryJson });
  return data;
}

export async function getCollection(id: number, limit = 50, offset = 0): Promise<{ collection: Collection; images: ImageRecord[]; total: number }> {
  const { data } = await api.get(`/collections/${id}`, { params: { limit, offset } });
  return data;
}

export async function addToCollection(collectionId: number, imageIds: number[]): Promise<void> {
  await api.post(`/collections/${collectionId}/images`, { image_ids: imageIds });
}

export async function removeFromCollection(collectionId: number, imageIds: number[]): Promise<void> {
  await api.delete(`/collections/${collectionId}/images`, { data: { image_ids: imageIds } });
}

export async function deleteCollection(id: number): Promise<void> {
  await api.delete(`/collections/${id}`);
}
