import { useState } from 'react'
import { useDispatch } from 'react-redux'
import { createInteraction, fetchInteractions } from '../store/interactionsSlice'

export default function InteractionForm() {
  const dispatch = useDispatch()
  const [loading, setLoading] = useState(false)
  const [success, setSuccess] = useState('')
  const [form, setForm] = useState({
    hcp_name: '',
    hcp_type: 'doctor',
    date: new Date().toISOString().split('T')[0],
    mode: 'visit',
    notes: '',
    follow_up: '',
  })

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setSuccess('')
    try {
      const result = await dispatch(createInteraction(form)).unwrap()
      setSuccess(`✅ Interaction logged! AI Summary: ${result.summary}`)
      dispatch(fetchInteractions())
      setForm({
        hcp_name: '',
        hcp_type: 'doctor',
        date: new Date().toISOString().split('T')[0],
        mode: 'visit',
        notes: '',
        follow_up: '',
      })
    } catch (err) {
      setSuccess(`❌ Error: ${JSON.stringify(err)}`)
    }
    setLoading(false)
  }

  const inputClass = "w-full border border-gray-300 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
  const labelClass = "block text-sm font-medium text-gray-700 mb-1"

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 max-w-2xl">
      <h2 className="text-lg font-semibold text-gray-800 mb-6">Log New HCP Interaction</h2>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className={labelClass}>HCP Name *</label>
            <input
              name="hcp_name"
              value={form.hcp_name}
              onChange={handleChange}
              required
              placeholder="Dr. Sharma"
              className={inputClass}
            />
          </div>
          <div>
            <label className={labelClass}>HCP Type</label>
            <select name="hcp_type" value={form.hcp_type} onChange={handleChange} className={inputClass}>
              <option value="doctor">Doctor</option>
              <option value="pharmacist">Pharmacist</option>
              <option value="nurse">Nurse</option>
              <option value="other">Other</option>
            </select>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className={labelClass}>Date *</label>
            <input
              type="date"
              name="date"
              value={form.date}
              onChange={handleChange}
              required
              className={inputClass}
            />
          </div>
          <div>
            <label className={labelClass}>Mode</label>
            <select name="mode" value={form.mode} onChange={handleChange} className={inputClass}>
              <option value="visit">Visit</option>
              <option value="call">Call</option>
              <option value="email">Email</option>
              <option value="virtual">Virtual</option>
            </select>
          </div>
        </div>

        <div>
          <label className={labelClass}>Interaction Notes *</label>
          <textarea
            name="notes"
            value={form.notes}
            onChange={handleChange}
            required
            rows={4}
            placeholder="Discussed new diabetes trial results with Dr. Sharma. She showed interest in the Phase 3 data..."
            className={inputClass}
          />
        </div>

        <div>
          <label className={labelClass}>Follow-up Date (optional)</label>
          <input
            type="date"
            name="follow_up"
            value={form.follow_up}
            onChange={handleChange}
            className={inputClass}
          />
        </div>

        {success && (
          <div className={`p-4 rounded-lg text-sm ${success.startsWith('✅') ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>
            {success}
          </div>
        )}

        <button
          type="submit"
          disabled={loading}
          className="w-full bg-blue-600 hover:bg-blue-700 text-white font-medium py-2.5 rounded-lg transition-colors disabled:opacity-50"
        >
          {loading ? '⏳ Saving & Generating AI Summary...' : '💾 Log Interaction'}
        </button>
      </form>
    </div>
  )
}