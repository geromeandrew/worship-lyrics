import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { lineupsApi } from '../services/api'
import type { Lineup, LineupCreate, AvailableSong, PowerPointStatus } from '../types'
import { FiPlus, FiEdit2, FiTrash2, FiDownload, FiPlay, FiMusic, FiCalendar, FiClock, FiFileText, FiCheck, FiX, FiArrowUp, FiArrowDown } from 'react-icons/fi'

export default function Lineups() {
  const [showForm, setShowForm] = useState(false)
  const [editingLineup, setEditingLineup] = useState<Lineup | null>(null)
  const [selectedLineup, setSelectedLineup] = useState<Lineup | null>(null)
  const [showSongSelector, setShowSongSelector] = useState(false)
  const [generatingPowerPoint, setGeneratingPowerPoint] = useState<number | null>(null)
  const [selectedSongsForForm, setSelectedSongsForForm] = useState<number[]>([])
  const queryClient = useQueryClient()

  const { data: lineups = [], isLoading } = useQuery({
    queryKey: ['lineups'],
    queryFn: () => lineupsApi.list(),
  })

  const { data: availableSongs = [] } = useQuery({
    queryKey: ['available-songs'],
    queryFn: () => lineupsApi.getAvailableSongs(),
  })

  const createMutation = useMutation({
    mutationFn: lineupsApi.create,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['lineups'] })
      setShowForm(false)
      setSelectedSongsForForm([])
      reset()
    },
  })

  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<LineupCreate> }) =>
      lineupsApi.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['lineups'] })
      setEditingLineup(null)
      setSelectedSongsForForm([])
      reset()
    },
  })

  const deleteMutation = useMutation({
    mutationFn: lineupsApi.delete,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['lineups'] })
      setSelectedLineup(null)
    },
  })

  const addSongMutation = useMutation({
    mutationFn: ({ lineupId, songId, orderIndex }: { lineupId: number; songId: number; orderIndex: number }) =>
      lineupsApi.addSong(lineupId, songId, orderIndex),
    onSuccess: (updatedLineup) => {
      queryClient.invalidateQueries({ queryKey: ['lineups'] })
      setSelectedLineup(updatedLineup)
      setShowSongSelector(false)
    },
  })

  const removeSongMutation = useMutation({
    mutationFn: ({ lineupId, lineupSongId }: { lineupId: number; lineupSongId: number }) =>
      lineupsApi.removeSong(lineupId, lineupSongId),
    onSuccess: (updatedLineup) => {
      queryClient.invalidateQueries({ queryKey: ['lineups'] })
      setSelectedLineup(updatedLineup)
    },
  })

  const generatePowerPointMutation = useMutation({
    mutationFn: (lineupId: number) => lineupsApi.generatePowerPoint(lineupId, true),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['lineups'] })
      setGeneratingPowerPoint(null)
    },
    onError: () => {
      setGeneratingPowerPoint(null)
    },
  })

  const downloadPowerPointMutation = useMutation({
    mutationFn: lineupsApi.downloadPowerPoint,
    onSuccess: (blob, lineupId) => {
      const lineup = lineups.find(l => l.id === lineupId)
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.style.display = 'none'
      a.href = url
      a.download = `${lineup?.name || 'lineup'}.pptx`
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
    },
  })

  const { register, handleSubmit, reset, formState: { errors } } = useForm<LineupCreate>()

  const onSubmit = (data: LineupCreate) => {
    // Fix datetime parsing - convert date string to ISO datetime if provided
    const formattedData = {
      ...data,
      service_date: data.service_date ? `${data.service_date}T10:00:00Z` : undefined,
      song_ids: selectedSongsForForm
    }
    
    if (editingLineup) {
      updateMutation.mutate({ id: editingLineup.id, data: formattedData })
    } else {
      createMutation.mutate(formattedData)
    }
  }

  const handleEdit = (lineup: Lineup) => {
    setEditingLineup(lineup)
    setShowForm(true)
    setSelectedSongsForForm(lineup.lineup_songs.map(ls => ls.song_id))
    reset({
      name: lineup.name,
      description: lineup.description || '',
      service_date: lineup.service_date ? lineup.service_date.split('T')[0] : '',
      service_type: lineup.service_type || '',
    })
  }

  const handleAddSong = (songId: number) => {
    if (selectedLineup) {
      const nextOrder = selectedLineup.lineup_songs.length + 1
      addSongMutation.mutate({
        lineupId: selectedLineup.id,
        songId,
        orderIndex: nextOrder,
      })
    }
  }

  const handleRemoveSong = (lineupSongId: number) => {
    if (selectedLineup) {
      removeSongMutation.mutate({
        lineupId: selectedLineup.id,
        lineupSongId,
      })
    }
  }

  const handleGeneratePowerPoint = (lineupId: number) => {
    setGeneratingPowerPoint(lineupId)
    generatePowerPointMutation.mutate(lineupId)
  }

  const handleDownloadPowerPoint = (lineupId: number) => {
    downloadPowerPointMutation.mutate(lineupId)
  }

  const handleDeleteLineup = (lineupId: number) => {
    if (window.confirm('Are you sure you want to delete this lineup?')) {
      deleteMutation.mutate(lineupId)
    }
  }

  const cancelForm = () => {
    setShowForm(false)
    setEditingLineup(null)
    setSelectedSongsForForm([])
    reset()
  }

  const filteredAvailableSongs = availableSongs.filter((song: AvailableSong) => 
    !selectedLineup?.lineup_songs.some(ls => ls.song_id === song.id)
  )

  const handleAddSongToForm = (songId: number) => {
    if (!selectedSongsForForm.includes(songId)) {
      setSelectedSongsForForm([...selectedSongsForForm, songId])
    }
  }

  const handleRemoveSongFromForm = (songId: number) => {
    setSelectedSongsForForm(selectedSongsForForm.filter(id => id !== songId))
  }

  const getSelectedSongsForForm = () => {
    return availableSongs.filter(song => selectedSongsForForm.includes(song.id))
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900">Lineups</h1>
        <button
          onClick={() => setShowForm(true)}
          className="bg-primary text-white px-4 py-2 rounded-md hover:bg-blue-600"
        >
          Create Lineup
        </button>
      </div>

      {/* Lineup Form */}
      {showForm && (
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <h2 className="text-lg font-semibold mb-4">
            {editingLineup ? 'Edit Lineup' : 'Create New Lineup'}
          </h2>
          <form onSubmit={handleSubmit(onSubmit)} className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Name *
              </label>
              <input
                {...register('name', { required: 'Name is required' })}
                type="text"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
              />
              {errors.name && (
                <p className="text-red-500 text-sm mt-1">{errors.name.message}</p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Service Type
              </label>
              <input
                {...register('service_type')}
                type="text"
                placeholder="e.g., Sunday Service, Youth, Christmas"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Service Date
              </label>
              <input
                {...register('service_date')}
                type="date"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
              />
            </div>

            <div className="md:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Description
              </label>
              <textarea
                {...register('description')}
                rows={3}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
              />
            </div>

            {/* Song Selection Section */}
            <div className="md:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Songs for Lineup
              </label>
              
              {/* Selected Songs */}
              {getSelectedSongsForForm().length > 0 && (
                <div className="mb-3">
                  <h4 className="text-sm font-medium text-gray-600 mb-2">Selected Songs ({getSelectedSongsForForm().length})</h4>
                  <div className="space-y-2 max-h-32 overflow-y-auto border rounded-md p-2 bg-gray-50">
                    {getSelectedSongsForForm().map((song, index) => (
                      <div key={song.id} className="flex items-center justify-between p-2 bg-white rounded border">
                        <div className="flex items-center space-x-2">
                          <span className="text-sm font-medium text-gray-500">#{index + 1}</span>
                          <div>
                            <p className="text-sm font-medium">{song.title}</p>
                            <p className="text-xs text-gray-500">{song.artist || 'Unknown Artist'}</p>
                          </div>
                          {song.has_powerpoint ? (
                            <span className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded">PPTX</span>
                          ) : (
                            <span className="px-2 py-1 bg-yellow-100 text-yellow-800 text-xs rounded">No PPTX</span>
                          )}
                        </div>
                        <button
                          type="button"
                          onClick={() => handleRemoveSongFromForm(song.id)}
                          className="text-red-600 hover:text-red-800 p-1"
                          title="Remove song"
                        >
                          <FiX className="w-4 h-4" />
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Available Songs */}
              <div>
                <h4 className="text-sm font-medium text-gray-600 mb-2">Available Songs</h4>
                <div className="border rounded-md max-h-48 overflow-y-auto">
                  {availableSongs
                    .filter(song => !selectedSongsForForm.includes(song.id))
                    .map((song) => (
                    <div key={song.id} className="flex items-center justify-between p-3 border-b last:border-b-0 hover:bg-gray-50">
                      <div className="flex items-center space-x-3">
                        <div>
                          <p className="text-sm font-medium">{song.title}</p>
                          <p className="text-xs text-gray-500">
                            {song.artist || 'Unknown Artist'}
                            {song.key && ` • Key: ${song.key}`}
                            {song.tempo && ` • ${song.tempo}`}
                          </p>
                        </div>
                        {song.has_powerpoint ? (
                          <span className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded">PPTX</span>
                        ) : (
                          <span className="px-2 py-1 bg-yellow-100 text-yellow-800 text-xs rounded">No PPTX</span>
                        )}
                      </div>
                      <button
                        type="button"
                        onClick={() => handleAddSongToForm(song.id)}
                        className="bg-primary text-white px-3 py-1 rounded text-sm hover:bg-blue-600"
                      >
                        <FiPlus className="w-4 h-4" />
                      </button>
                    </div>
                  ))}
                  {availableSongs.filter(song => !selectedSongsForForm.includes(song.id)).length === 0 && (
                    <div className="p-4 text-center text-gray-500 text-sm">
                      {selectedSongsForForm.length > 0 ? 'All songs selected' : 'No songs available'}
                    </div>
                  )}
                </div>
              </div>
            </div>

            <div className="md:col-span-2 flex gap-2">
              <button
                type="submit"
                disabled={createMutation.isPending || updateMutation.isPending}
                className="bg-primary text-white px-4 py-2 rounded-md hover:bg-blue-600 disabled:opacity-50"
              >
                {createMutation.isPending || updateMutation.isPending
                  ? 'Saving...'
                  : editingLineup
                  ? 'Update Lineup'
                  : 'Create Lineup'}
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

      {/* Song Selector Modal */}
      {showSongSelector && selectedLineup && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white p-6 rounded-lg shadow-lg max-w-2xl w-full mx-4 max-h-96 overflow-y-auto">
            <h3 className="text-lg font-semibold mb-4">Add Song to Lineup</h3>
            <div className="space-y-2">
              {filteredAvailableSongs.map((song: AvailableSong) => (
                <div
                  key={song.id}
                  className="flex items-center justify-between p-3 border rounded-md hover:bg-gray-50"
                >
                  <div>
                    <p className="font-medium">{song.title}</p>
                    <p className="text-sm text-gray-600">
                      {song.artist || 'Unknown Artist'}
                      {song.has_powerpoint ? (
                        <span className="ml-2 px-2 py-1 bg-green-100 text-green-800 text-xs rounded">
                          Has PowerPoint
                        </span>
                      ) : (
                        <span className="ml-2 px-2 py-1 bg-yellow-100 text-yellow-800 text-xs rounded">
                          No PowerPoint
                        </span>
                      )}
                    </p>
                  </div>
                  <button
                    onClick={() => handleAddSong(song.id)}
                    className="bg-primary text-white px-3 py-1 rounded text-sm hover:bg-blue-600"
                  >
                    Add
                  </button>
                </div>
              ))}
              {filteredAvailableSongs.length === 0 && (
                <p className="text-gray-500 text-center py-4">All songs are already in this lineup</p>
              )}
            </div>
            <div className="mt-4 flex justify-end">
              <button
                onClick={() => setShowSongSelector(false)}
                className="bg-gray-300 text-gray-700 px-4 py-2 rounded-md hover:bg-gray-400"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Lineups List */}
        <div className="bg-white rounded-lg shadow-sm border">
          <div className="p-4 border-b">
            <h2 className="text-lg font-semibold">All Lineups</h2>
          </div>
          <div className="divide-y divide-gray-200">
            {isLoading ? (
              <div className="p-8 text-center">Loading lineups...</div>
            ) : lineups.length === 0 ? (
              <div className="p-8 text-center text-gray-500">
                No lineups yet. Create your first lineup!
              </div>
            ) : (
              lineups.map((lineup) => (
                <div
                  key={lineup.id}
                  className={`p-4 cursor-pointer hover:bg-gray-50 ${
                    selectedLineup?.id === lineup.id ? 'bg-blue-50 border-l-4 border-primary' : ''
                  }`}
                  onClick={() => setSelectedLineup(lineup)}
                >
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="font-medium text-gray-900">{lineup.name}</h3>
                      <p className="text-sm text-gray-600">
                        {lineup.lineup_songs.length} songs
                        {lineup.service_date && ` • ${new Date(lineup.service_date).toLocaleDateString()}`}
                      </p>
                    </div>
                    <div className="flex items-center space-x-2">
                      {lineup.service_type && (
                        <span className="px-2 py-1 bg-purple-100 text-purple-800 text-xs rounded">
                          {lineup.service_type}
                        </span>
                      )}
                      {lineup.google_drive_file_id && (
                        <span className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded">
                          <FiFileText className="inline w-3 h-3 mr-1" />
                          PowerPoint Ready
                        </span>
                      )}
                      <button
                        onClick={(e) => {
                          e.stopPropagation()
                          handleEdit(lineup)
                        }}
                        className="text-primary hover:underline text-sm p-1"
                        title="Edit lineup"
                      >
                        <FiEdit2 className="w-4 h-4" />
                      </button>
                      <button
                        onClick={(e) => {
                          e.stopPropagation()
                          handleDeleteLineup(lineup.id)
                        }}
                        className="text-red-600 hover:underline text-sm p-1"
                        title="Delete lineup"
                      >
                        <FiTrash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Lineup Details */}
        <div className="bg-white rounded-lg shadow-sm border">
          {selectedLineup ? (
            <>
              <div className="p-4 border-b">
                <div className="flex items-center justify-between">
                  <h2 className="text-lg font-semibold">{selectedLineup.name}</h2>
                  <div className="flex space-x-2">
                    <button
                      onClick={() => setShowSongSelector(true)}
                      className="bg-accent text-white px-3 py-1 rounded text-sm hover:bg-green-600"
                    >
                      Add Song
                    </button>
                    <button
                      onClick={() => handleGeneratePowerPoint(selectedLineup.id)}
                      disabled={generatingPowerPoint === selectedLineup.id || selectedLineup.lineup_songs.length === 0}
                      className="bg-green-600 text-white px-3 py-1 rounded text-sm hover:bg-green-700 disabled:opacity-50"
                    >
                      {generatingPowerPoint === selectedLineup.id ? 'Generating...' : 'Generate PowerPoint'}
                    </button>
                    <button
                      onClick={() => handleDownloadPowerPoint(selectedLineup.id)}
                      disabled={downloadPowerPointMutation.isPending || selectedLineup.lineup_songs.length === 0}
                      className="bg-primary text-white px-3 py-1 rounded text-sm hover:bg-blue-600 disabled:opacity-50"
                    >
                      {downloadPowerPointMutation.isPending ? 'Downloading...' : 'Download PPTX'}
                    </button>
                  </div>
                </div>
                {selectedLineup.description && (
                  <p className="text-sm text-gray-600 mt-2">{selectedLineup.description}</p>
                )}
              </div>
              <div className="divide-y divide-gray-200">
                {selectedLineup.lineup_songs.length === 0 ? (
                  <div className="p-8 text-center text-gray-500">
                    No songs in this lineup. Add some songs to get started!
                  </div>
                ) : (
                  selectedLineup.lineup_songs
                    .sort((a, b) => a.order_index - b.order_index)
                    .map((lineupSong, index) => (
                      <div key={lineupSong.id} className="p-4 flex items-center justify-between">
                        <div className="flex items-center space-x-3">
                          <span className="flex items-center justify-center w-6 h-6 bg-gray-100 text-gray-600 text-sm rounded-full">
                            {index + 1}
                          </span>
                          <div>
                            <p className="font-medium text-gray-900">{lineupSong.song.title}</p>
                            <p className="text-sm text-gray-600">
                              {lineupSong.song.artist || 'Unknown Artist'}
                              {lineupSong.key_override && ` • Key: ${lineupSong.key_override}`}
                            </p>
                            {lineupSong.notes && (
                              <p className="text-sm text-gray-500 italic">{lineupSong.notes}</p>
                            )}
                          </div>
                        </div>
                        <div className="flex items-center space-x-2">
                          {lineupSong.song.google_drive_file_id ? (
                            <span className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded">
                              PPTX
                            </span>
                          ) : (
                            <span className="px-2 py-1 bg-red-100 text-red-800 text-xs rounded">
                              No PPTX
                            </span>
                          )}
                          <button
                            onClick={() => handleRemoveSong(lineupSong.id)}
                            className="text-red-600 hover:underline text-sm"
                          >
                            Remove
                          </button>
                        </div>
                      </div>
                    ))
                )}
              </div>
            </>
          ) : (
            <div className="p-8 text-center text-gray-500">
              Select a lineup to view details
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
