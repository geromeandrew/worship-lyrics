import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { songsApi } from '../services/api'
import type { Song, SongCreate } from '../types'

export default function Songs() {
  const [searchQuery, setSearchQuery] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [editingSong, setEditingSong] = useState<Song | null>(null)
  const [uploadingSong, setUploadingSong] = useState<Song | null>(null)
  const queryClient = useQueryClient()

  const { data: songs = [], isLoading } = useQuery({
    queryKey: ['songs', searchQuery],
    queryFn: () => songsApi.list(searchQuery || undefined),
  })

  const createMutation = useMutation({
    mutationFn: songsApi.create,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['songs'] })
      setShowForm(false)
      reset()
    },
  })

  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<SongCreate> }) =>
      songsApi.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['songs'] })
      setEditingSong(null)
      reset()
    },
  })

  const deleteMutation = useMutation({
    mutationFn: songsApi.delete,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['songs'] })
    },
  })

  const uploadMutation = useMutation({
    mutationFn: ({ id, file }: { id: number; file: File }) =>
      songsApi.uploadPptx(id, file),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['songs'] })
      setUploadingSong(null)
    },
  })

  const { register, handleSubmit, reset, formState: { errors } } = useForm<SongCreate>()

  const onSubmit = (data: SongCreate) => {
    if (editingSong) {
      updateMutation.mutate({ id: editingSong.id, data })
    } else {
      createMutation.mutate(data)
    }
  }

  const handleEdit = (song: Song) => {
    setEditingSong(song)
    setShowForm(true)
    reset({
      title: song.title,
      artist: song.artist || '',
      key: song.key || '',
      tempo: song.tempo || '',
      genre: song.genre || '',
      tags: song.tags || '',
      lyrics: song.lyrics || '',
      notes: song.notes || '',
    })
  }

  const handleDelete = (song: Song) => {
    if (confirm(`Are you sure you want to delete "${song.title}"?`)) {
      deleteMutation.mutate(song.id)
    }
  }

  const handleFileUpload = (song: Song, event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (file) {
      uploadMutation.mutate({ id: song.id, file })
    }
  }

  const cancelForm = () => {
    setShowForm(false)
    setEditingSong(null)
    reset()
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900">Songs</h1>
        <button
          onClick={() => setShowForm(true)}
          className="bg-primary text-white px-4 py-2 rounded-md hover:bg-blue-600"
        >
          Add Song
        </button>
      </div>

      {/* Search */}
      <div className="bg-white p-4 rounded-lg shadow-sm border">
        <input
          type="text"
          placeholder="Search songs by title, artist, or tags..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
        />
      </div>

      {/* Song Form */}
      {showForm && (
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <h2 className="text-lg font-semibold mb-4">
            {editingSong ? 'Edit Song' : 'Add New Song'}
          </h2>
          <form onSubmit={handleSubmit(onSubmit)} className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Title *
              </label>
              <input
                {...register('title', { required: 'Title is required' })}
                type="text"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
              />
              {errors.title && (
                <p className="text-red-500 text-sm mt-1">{errors.title.message}</p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Artist
              </label>
              <input
                {...register('artist')}
                type="text"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Key
              </label>
              <input
                {...register('key')}
                type="text"
                placeholder="e.g., C, Am, F#"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Tempo
              </label>
              <input
                {...register('tempo')}
                type="text"
                placeholder="e.g., Slow, 120 BPM"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Genre
              </label>
              <input
                {...register('genre')}
                type="text"
                placeholder="e.g., Worship, Contemporary"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Tags
              </label>
              <input
                {...register('tags')}
                type="text"
                placeholder="e.g., praise, communion, christmas"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
              />
            </div>

            <div className="md:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Lyrics
              </label>
              <textarea
                {...register('lyrics')}
                rows={6}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
              />
            </div>

            <div className="md:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Notes
              </label>
              <textarea
                {...register('notes')}
                rows={3}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
              />
            </div>

            <div className="md:col-span-2 flex gap-2">
              <button
                type="submit"
                disabled={createMutation.isPending || updateMutation.isPending}
                className="bg-primary text-white px-4 py-2 rounded-md hover:bg-blue-600 disabled:opacity-50"
              >
                {createMutation.isPending || updateMutation.isPending
                  ? 'Saving...'
                  : editingSong
                  ? 'Update Song'
                  : 'Add Song'}
              </button>
              <button
                type="button"
                onClick={cancelForm}
                className="bg-gray-300 text-gray-700 px-4 py-2 rounded-md hover:bg-gray-400"
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Songs List */}
      <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
        {isLoading ? (
          <div className="p-8 text-center">Loading songs...</div>
        ) : songs.length === 0 ? (
          <div className="p-8 text-center text-gray-500">
            {searchQuery ? 'No songs found matching your search.' : 'No songs yet. Add your first song!'}
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Song
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Key
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Tempo
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    PowerPoint
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {songs.map((song) => (
                  <tr key={song.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4">
                      <div>
                        <div className="text-sm font-medium text-gray-900">{song.title}</div>
                        <div className="text-sm text-gray-500">{song.artist || 'Unknown Artist'}</div>
                      </div>
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-900">
                      {song.key && (
                        <span className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded">
                          {song.key}
                        </span>
                      )}
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-900">{song.tempo}</td>
                    <td className="px-6 py-4">
                      {song.google_drive_file_id ? (
                        <span className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded">
                          {song.google_drive_file_name || 'Uploaded'}
                        </span>
                      ) : (
                        <div>
                          <input
                            type="file"
                            accept=".pptx,.ppt"
                            onChange={(e) => handleFileUpload(song, e)}
                            className="hidden"
                            id={`upload-${song.id}`}
                          />
                          <label
                            htmlFor={`upload-${song.id}`}
                            className="cursor-pointer text-primary hover:underline text-sm"
                          >
                            Upload PPTX
                          </label>
                        </div>
                      )}
                    </td>
                    <td className="px-6 py-4 text-sm font-medium space-x-2">
                      <button
                        onClick={() => handleEdit(song)}
                        className="text-primary hover:underline"
                      >
                        Edit
                      </button>
                      <button
                        onClick={() => handleDelete(song)}
                        className="text-red-600 hover:underline"
                        disabled={deleteMutation.isPending}
                      >
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
