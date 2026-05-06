import api from './client';
import type { ImageDetail, ImageRecord, ReversePromptResult } from './types';

export async function listImages(limit = 50, offset = 0): Promise<{ images: ImageRecord[]; total: number }> {
  const { data } = await api.get('/images', { params: { limit, offset } });
  return data;
}

export async function getImageDetail(id: number): Promise<ImageDetail> {
  const { data } = await api.get(`/images/${id}`);
  return data;
}

export async function deleteImage(id: number): Promise<void> {
  await api.delete(`/images/${id}`);
}

export async function getReversePrompt(id: number, method = 'clip_interrogator'): Promise<ReversePromptResult> {
  const { data } = await api.post(`/images/${id}/reverse-prompt`, { method });
  return data;
}

export function thumbnailUrl(thumbnailPath: string): string {
  return `/thumbnails/${thumbnailPath}`;
}

export function fullImageUrl(id: number): string {
  return `/api/images/${id}/file`;
}
