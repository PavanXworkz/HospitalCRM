import { useState } from 'react'
import InteractionForm from './InteractionForm'
import ChatInterface from './ChatInterface'
import InteractionList from './InteractionList'

export default function App() {
  const [activeTab, setActiveTab] = useState('form')

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-blue-700">PharmaConnect CRM</h1>
            <p className="text-sm text-gray-500">HCP Interaction Management</p>
          </div>
          <span className="text-xs bg-blue-100 text-blue-700 px-3 py-1 rounded-full font-medium">
            Powered by LangGraph + Gemma2
          </span>
        </div>
      </header>

      {/* Tabs */}
      <div className="max-w-6xl mx-auto px-6 mt-6">
        <div className="flex gap-2 border-b border-gray-200 mb-6">
          {['form', 'chat', 'list'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-6 py-2 text-sm font-medium rounded-t-lg transition-colors ${
                activeTab === tab
                  ? 'bg-blue-600 text-white'
                  : 'text-gray-500 hover:text-blue-600'
              }`}
            >
              {tab === 'form' && '📋 Log Interaction'}
              {tab === 'chat' && '💬 AI Chat'}
              {tab === 'list' && '📊 All Interactions'}
            </button>
          ))}
        </div>

        {/* Tab Content */}
        {activeTab === 'form' && <InteractionForm />}
        {activeTab === 'chat' && <ChatInterface />}
        {activeTab === 'list' && <InteractionList />}
      </div>
    </div>
  )
}