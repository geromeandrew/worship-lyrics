import axios from 'axios'
import type { Song, SongCreate, Lineup, LineupCreate, LoginRequest, RegisterRequest, Token, User, PowerPointStatus, PowerPointGenerationResult, AvailableSong } from '../types'

const API_BASE_URL = 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_BASE_URL,
})

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Auth API
export const authApi = {
  login: async (data: LoginRequest): Promise<Token> => {
    const formData = new FormData()
    formData.append('username', data.username)
    formData.append('password', data.password)
    const response = await api.post('/auth/token', formData)
    return response.data
  },
  register: async (data: RegisterRequest): Promise<User> => {
    const response = await api.post('/auth/register', data)
    return response.data
  },
}

// Songs API
export const songsApi = {
  list: async (q?: string): Promise<Song[]> => {
    const response = await api.get('/songs', { params: { q } })
    return response.data
  },
  get: async (id: number): Promise<Song> => {
    const response = await api.get(`/songs/${id}`)
    return response.data
  },
  create: async (data: SongCreate): Promise<Song> => {
    const response = await api.post('/songs', data)
    return response.data
  },
  update: async (id: number, data: Partial<SongCreate>): Promise<Song> => {
    const response = await api.put(`/songs/${id}`, data)
    return response.data
  },
  delete: async (id: number): Promise<void> => {
    await api.delete(`/songs/${id}`)
  },
  uploadPptx: async (id: number, file: File): Promise<Song> => {
    const formData = new FormData()
    formData.append('file', file)
    const response = await api.post(`/songs/${id}/upload-pptx`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    return response.data
  },
}

// Lineups API
export const lineupsApi = {
  list: async (): Promise<Lineup[]> => {
    const response = await api.get('/lineups')
    return response.data
  },
  get: async (id: number): Promise<Lineup> => {
    const response = await api.get(`/lineups/${id}`)
    return response.data
  },
  create: async (data: LineupCreate): Promise<Lineup> => {
    const response = await api.post('/lineups', data)
    return response.data
  },
  update: async (id: number, data: Partial<LineupCreate>): Promise<Lineup> => {
    const response = await api.put(`/lineups/${id}`, data)
    return response.data
  },
  delete: async (id: number): Promise<void> => {
    await api.delete(`/lineups/${id}`)
  },
  addSong: async (lineupId: number, songId: number, orderIndex: number, notes?: string, keyOverride?: string): Promise<Lineup> => {
    const response = await api.post(`/lineups/${lineupId}/songs`, {
      song_id: songId,
      order_index: orderIndex,
      notes,
      key_override: keyOverride,
    })
    return response.data
  },
  removeSong: async (lineupId: number, lineupSongId: number): Promise<Lineup> => {
    const response = await api.delete(`/lineups/${lineupId}/songs/${lineupSongId}`)
    return response.data
  },
  reorderSongs: async (lineupId: number, order: number[]): Promise<Lineup> => {
    const response = await api.post(`/lineups/${lineupId}/reorder`, order)
    return response.data
  },
  getAvailableSongs: async (): Promise<AvailableSong[]> => {
    const response = await api.get('/lineups/songs/available')
    return response.data
  },
  generatePowerPoint: async (lineupId: number, uploadToDrive: boolean = true): Promise<PowerPointGenerationResult> => {
    const response = await api.post(`/lineups/${lineupId}/generate-powerpoint`, null, {
      params: { upload_to_drive: uploadToDrive }
    })
    return response.data
  },
  downloadPowerPoint: async (lineupId: number): Promise<Blob> => {
    const response = await api.get(`/lineups/${lineupId}/download-powerpoint`, {
      responseType: 'blob'
    })
    return response.data
  },
  getPowerPointStatus: async (lineupId: number): Promise<PowerPointStatus> => {
    const response = await api.get(`/lineups/${lineupId}/powerpoint-status`)
    return response.data
  },
}

// Export API
export const exportApi = {
  exportLineupPptx: async (lineupId: number): Promise<Blob> => {
    const response = await api.get(`/export/lineup/${lineupId}/pptx`, {
      responseType: 'blob'
    })
    return response.data
  },
}

export default api
