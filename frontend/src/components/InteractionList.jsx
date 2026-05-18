import { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { fetchInteractions } from '../store/interactionsSlice'

export default function InteractionList() {
  const dispatch = useDispatch()
  const { list, loading } = useSelector((state) => state.interactions)

  useEffect(() => {
    dispatch(fetchInteractions())
  }, [dispatch])

  const modeColor = {
    visit: 'bg-green-100 text-green-700',
    call: 'bg-blue-100 text-blue-700',
    email: 'bg-purple-100 text-purple-700',
    virtual: 'bg-orange-100 text-orange-700',
  }

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-lg font-semibold text-gray-800">All Interactions</h2>
        <button
          onClick={() => dispatch(fetchInteractions())}
          className="text-sm text-blue-600 hover:text-blue-800 font-medium"
        >
          🔄 Refresh
        </button>
      </div>

      {loading && <p className="text-gray-400 text-sm">Loading...</p>}

      {!loading && list.length === 0 && (
        <div className="text-center py-12 text-gray-400">
          <p className="text-4xl mb-2">📋</p>
          <p>No interactions logged yet.</p>
          <p className="text-sm">Use the Log Interaction tab or AI Chat to add one.</p>
        </div>
      )}

      <div className="space-y-4">
        {list.map((item) => (
          <div key={item.id} className="border border-gray-100 rounded-lg p-4 hover:border-blue-200 transition-colors">
            <div className="flex items-start justify-between">
              <div>
                <h3 className="font-semibold text-gray-800">{item.hcp_name}</h3>
                <p className="text-xs text-gray-400">{item.hcp_type} · {item.date}</p>
              </div>
              <span className={`text-xs px-2 py-1 rounded-full font-medium ${modeColor[item.mode] || 'bg-gray-100 text-gray-600'}`}>
                {item.mode}
              </span>
            </div>
            {item.summary && (
              <p className="mt-2 text-sm text-blue-700 bg-blue-50 px-3 py-2 rounded-lg">
                🤖 {item.summary}
              </p>
            )}
            {item.notes && (
              <p className="mt-2 text-sm text-gray-600">{item.notes}</p>
            )}
            {item.follow_up && (
              <p className="mt-2 text-xs text-orange-600 font-medium">📅 Follow-up: {item.follow_up}</p>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}