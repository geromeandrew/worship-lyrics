import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { songsApi, lineupsApi } from '../services/api'

export default function Dashboard() {
  const { data: songs = [] } = useQuery({
    queryKey: ['songs'],
    queryFn: () => songsApi.list(),
  })

  const { data: lineups = [] } = useQuery({
    queryKey: ['lineups'],
    queryFn: () => lineupsApi.list(),
  })

  const recentSongs = songs.slice(0, 5)
  const recentLineups = lineups.slice(0, 5)
  const songsWithPptx = songs.filter(s => s.google_drive_file_id).length
  const totalSongs = songs.length

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600 mt-2">Welcome to your worship lyrics management system</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center">
            <div className="p-2 bg-blue-100 rounded-lg">
              <svg className="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19V6l12-3v13M9 19c0 1.1-.9 2-2 2s-2-.9-2-2 .9-2 2-2 2 .9 2 2zm12-3c0 1.1-.9 2-2 2s-2-.9-2-2 .9-2 2-2 2 .9 2 2z" />
              </svg>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Songs</p>
              <p className="text-2xl font-semibold text-gray-900">{totalSongs}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center">
            <div className="p-2 bg-green-100 rounded-lg">
              <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">With PowerPoint</p>
              <p className="text-2xl font-semibold text-gray-900">{songsWithPptx}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center">
            <div className="p-2 bg-purple-100 rounded-lg">
              <svg className="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
              </svg>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Lineups</p>
              <p className="text-2xl font-semibold text-gray-900">{lineups.length}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center">
            <div className="p-2 bg-yellow-100 rounded-lg">
              <svg className="w-6 h-6 text-yellow-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Completion Rate</p>
              <p className="text-2xl font-semibold text-gray-900">
                {totalSongs > 0 ? Math.round((songsWithPptx / totalSongs) * 100) : 0}%
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="bg-white p-6 rounded-lg shadow-sm border">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h2>
        <div className="flex flex-wrap gap-4">
          <Link
            to="/songs"
            className="inline-flex items-center px-4 py-2 bg-primary text-white rounded-md hover:bg-blue-600"
          >
            <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
            Add New Song
          </Link>
          <Link
            to="/lineups"
            className="inline-flex items-center px-4 py-2 bg-accent text-white rounded-md hover:bg-green-600"
          >
            <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
            Create Lineup
          </Link>
        </div>
      </div>

      {/* Recent Items */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Recent Songs */}
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">Recent Songs</h2>
            <Link to="/songs" className="text-primary hover:underline text-sm">
              View all
            </Link>
          </div>
          <div className="space-y-3">
            {recentSongs.length > 0 ? (
              recentSongs.map((song) => (
                <div key={song.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-md">
                  <div>
                    <p className="font-medium text-gray-900">{song.title}</p>
                    <p className="text-sm text-gray-600">{song.artist || 'Unknown Artist'}</p>
                  </div>
                  <div className="flex items-center space-x-2">
                    {song.key && (
                      <span className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded">{song.key}</span>
                    )}
                    {song.google_drive_file_id && (
                      <span className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded">PPTX</span>
                    )}
                  </div>
                </div>
              ))
            ) : (
              <p className="text-gray-500 text-center py-4">No songs yet. Add your first song!</p>
            )}
          </div>
        </div>

        {/* Recent Lineups */}
        <div className="bg-white p-6 rounded-lg shadow-sm border">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">Recent Lineups</h2>
            <Link to="/lineups" className="text-primary hover:underline text-sm">
              View all
            </Link>
          </div>
          <div className="space-y-3">
            {recentLineups.length > 0 ? (
              recentLineups.map((lineup) => (
                <div key={lineup.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-md">
                  <div>
                    <p className="font-medium text-gray-900">{lineup.name}</p>
                    <p className="text-sm text-gray-600">
                      {lineup.lineup_songs.length} songs
                      {lineup.service_date && ` • ${new Date(lineup.service_date).toLocaleDateString()}`}
                    </p>
                  </div>
                  {lineup.service_type && (
                    <span className="px-2 py-1 bg-purple-100 text-purple-800 text-xs rounded">
                      {lineup.service_type}
                    </span>
                  )}
                </div>
              ))
            ) : (
              <p className="text-gray-500 text-center py-4">No lineups yet. Create your first lineup!</p>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
