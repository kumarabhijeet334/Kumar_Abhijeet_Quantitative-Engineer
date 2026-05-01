import { useState, useRef, useEffect } from 'react'
import { Send, Loader2, ChevronDown, ChevronRight, Database, FileText, Sparkles, Clock } from 'lucide-react'
import { chatApi } from '../lib/api'
import ReactMarkdown from 'react-markdown'

const SUGGESTED_QUESTIONS = [
  'Which titles performed best in 2025?',
  'Why is Stellar Run trending recently?',
  'Compare Dark Orbit vs Last Kingdom.',
  'Which city had the strongest engagement last month?',
  'What explains weak comedy performance?',
  'What recommendations would you give for leadership?',
]

function ToolTrace({ trace }) {
  const [open, setOpen] = useState(false)
  if (!trace || trace.length === 0) return null

  return (
    <div className="mt-3 border border-ink-700 rounded-xl overflow-hidden">
      <button
        onClick={() => setOpen(!open)}
        className="w-full flex items-center gap-2 px-4 py-2.5 bg-ink-800 hover:bg-ink-700 transition-colors text-left"
      >
        {open ? <ChevronDown className="w-3 h-3 text-ink-600" /> : <ChevronRight className="w-3 h-3 text-ink-600" />}
        <span className="text-xs font-mono text-ink-600">Tool trace ({trace.length} calls)</span>
      </button>
      {open && (
        <div className="divide-y divide-ink-800">
          {trace.map((t, i) => (
            <div key={i} className="px-4 py-3 bg-ink-900">
              <div className="flex items-center gap-2 mb-1">
                {t.tool === 'query_structured_data' ? (
                  <Database className="w-3.5 h-3.5 text-cyan-400" />
                ) : (
                  <FileText className="w-3.5 h-3.5 text-gold-400" />
                )}
                <span className="font-mono text-xs text-white">{t.tool}</span>
                <span className={`ml-auto text-xs font-mono px-1.5 py-0.5 rounded ${t.status === 'success' ? 'bg-emerald-500/20 text-emerald-400' : 'bg-rose-500/20 text-rose-400'}`}>
                  {t.status}
                </span>
              </div>
              <div className="font-mono text-xs text-ink-600 truncate">
                {JSON.stringify(t.input)}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

function Message({ msg }) {
  const isUser = msg.role === 'user'
  return (
    <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : ''}`}>
      {/* Avatar */}
      <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center text-xs font-display font-bold
        ${isUser ? 'bg-gold-500 text-ink-950' : 'bg-ink-700 text-gold-400'}`}>
        {isUser ? 'U' : 'AI'}
      </div>

      <div className={`flex-1 max-w-[85%] ${isUser ? 'items-end' : 'items-start'} flex flex-col gap-1`}>
        <div className={`rounded-2xl px-4 py-3 ${isUser
          ? 'bg-gold-500/10 border border-gold-500/20 text-white'
          : 'bg-ink-800 border border-ink-700 text-gray-200'}`}>
          {isUser ? (
            <p className="font-body text-sm">{msg.content}</p>
          ) : (
            <div className="font-body text-sm prose prose-invert prose-sm max-w-none">
              <ReactMarkdown>{msg.content}</ReactMarkdown>
            </div>
          )}
        </div>
        {msg.tool_trace && <ToolTrace trace={msg.tool_trace} />}
        {msg.timestamp && (
          <span className="text-xs text-ink-600 font-mono px-1 flex items-center gap-1">
            <Clock className="w-2.5 h-2.5" />{msg.timestamp}
          </span>
        )}
      </div>
    </div>
  )
}

export default function ChatPanel() {
  const [messages, setMessages] = useState([])
  const [history, setHistory] = useState([]) // anthropic-format messages
  const [queryHistory, setQueryHistory] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const sendMessage = async (text) => {
    const content = text || input.trim()
    if (!content || loading) return
    setInput('')

    const ts = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })

    const userMsg = { role: 'user', content, timestamp: ts }
    setMessages(prev => [...prev, userMsg])

    const newHistory = [...history, { role: 'user', content }]
    setHistory(newHistory)
    setLoading(true)

    try {
      const { data } = await chatApi.query(newHistory)
      const aiMsg = {
        role: 'assistant',
        content: data.answer,
        tool_trace: data.tool_trace,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      }
      setMessages(prev => [...prev, aiMsg])
      setHistory(prev => [...prev, { role: 'assistant', content: data.answer }])
      setQueryHistory(prev => [{ q: content, ts }, ...prev.slice(0, 9)])
    } catch (e) {
      const errMsg = {
        role: 'assistant',
        content: `⚠️ Error: ${e.response?.data?.detail || e.message || 'Request failed'}`,
        timestamp: ts,
      }
      setMessages(prev => [...prev, errMsg])
    } finally {
      setLoading(false)
    }
  }

  const handleKey = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  return (
    <div className="flex h-full gap-4">
      {/* Left: Query History */}
      <div className="w-52 flex-shrink-0 hidden lg:flex flex-col gap-2">
        <h3 className="text-xs font-body font-medium text-ink-600 uppercase tracking-widest mb-1">Recent Queries</h3>
        {queryHistory.length === 0 ? (
          <p className="text-xs text-ink-700 font-body italic">No queries yet</p>
        ) : (
          queryHistory.map((q, i) => (
            <button key={i}
              onClick={() => sendMessage(q.q)}
              className="text-left text-xs font-body text-ink-600 hover:text-gold-400 border border-ink-800 hover:border-gold-500/30 rounded-lg px-3 py-2 bg-ink-900 hover:bg-ink-800 transition-all truncate"
            >
              {q.q}
            </button>
          ))
        )}
      </div>

      {/* Center: Chat */}
      <div className="flex-1 flex flex-col min-h-0">
        {/* Messages */}
        <div className="flex-1 overflow-y-auto space-y-5 pr-1 pb-4">
          {messages.length === 0 && (
            <div className="text-center py-12">
              <div className="w-14 h-14 rounded-2xl bg-gold-500/10 border border-gold-500/20 flex items-center justify-center mx-auto mb-4">
                <Sparkles className="w-6 h-6 text-gold-400" />
              </div>
              <h3 className="font-display text-xl text-white mb-2">Ask CineInsight</h3>
              <p className="text-ink-600 font-body text-sm mb-8">Your AI analytics assistant powered by multi-source intelligence</p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 max-w-xl mx-auto">
                {SUGGESTED_QUESTIONS.map((q, i) => (
                  <button key={i}
                    onClick={() => sendMessage(q)}
                    className="text-left text-sm font-body text-ink-600 hover:text-white bg-ink-800 hover:bg-ink-700 border border-ink-700 hover:border-gold-500/30 rounded-xl px-4 py-3 transition-all"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          )}
          {messages.map((msg, i) => <Message key={i} msg={msg} />)}
          {loading && (
            <div className="flex gap-3">
              <div className="w-8 h-8 rounded-full bg-ink-700 flex items-center justify-center">
                <Loader2 className="w-4 h-4 text-gold-400 animate-spin" />
              </div>
              <div className="bg-ink-800 border border-ink-700 rounded-2xl px-4 py-3">
                <div className="flex gap-1 items-center">
                  <span className="w-2 h-2 bg-gold-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                  <span className="w-2 h-2 bg-gold-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                  <span className="w-2 h-2 bg-gold-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        {/* Input */}
        <div className="pt-4 border-t border-ink-800">
          <div className="flex gap-3 items-end">
            <textarea
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={handleKey}
              placeholder="Ask about movies, audience trends, regional performance…"
              rows={2}
              className="flex-1 bg-ink-800 border border-ink-700 focus:border-gold-500/60 rounded-xl px-4 py-3 text-white font-body text-sm placeholder-ink-600 focus:outline-none resize-none transition-colors"
            />
            <button
              onClick={() => sendMessage()}
              disabled={!input.trim() || loading}
              className="h-12 w-12 flex-shrink-0 bg-gold-500 hover:bg-gold-400 disabled:opacity-30 disabled:cursor-not-allowed rounded-xl flex items-center justify-center transition-colors"
            >
              <Send className="w-4 h-4 text-ink-950" />
            </button>
          </div>
          <p className="text-xs text-ink-700 font-mono mt-2">
            Shift+Enter for new line · Enter to send · Sources cited automatically
          </p>
        </div>
      </div>
    </div>
  )
}
