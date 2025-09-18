export interface Song {
  id: number
  title: string
  artist?: string
  key?: string
  tempo?: string
  genre?: string
  tags?: string
  lyrics?: string
  notes?: string
  google_drive_file_id?: string
  google_drive_file_name?: string
  is_active: boolean
  created_at: string
  updated_at?: string
}

export interface SongCreate {
  title: string
  artist?: string
  key?: string
  tempo?: string
  genre?: string
  tags?: string
  lyrics?: string
  notes?: string
  is_active?: boolean
}

export interface LineupSong {
  id: number
  lineup_id: number
  song_id: number
  order_index: number
  notes?: string
  key_override?: string
  song: Song
}

export interface Lineup {
  id: number
  name: string
  description?: string
  service_date?: string
  service_type?: string
  is_active: boolean
  created_at: string
  updated_at?: string
  lineup_songs: LineupSong[]
}

export interface LineupCreate {
  name: string
  description?: string
  service_date?: string
  service_type?: string
  song_ids?: number[]
}

export interface User {
  id: number
  email: string
  username: string
  full_name?: string
  is_active: boolean
  is_admin: boolean
  created_at: string
  updated_at?: string
}

export interface LoginRequest {
  username: string
  password: string
}

export interface RegisterRequest {
  email: string
  username: string
  full_name?: string
  password: string
}

export interface Token {
  access_token: string
  token_type: string
}
