import { useState } from 'react'
import { Film, MessageSquare, BarChart3, LogOut, ShieldCheck, Database, FileText } from 'lucide-react'
import { useAuth } from './hooks/useAuth'
import LoginPage from './components/LoginPage'
import ChatPanel from './components/ChatPanel'
import DashboardPanel from './components/DashboardPanel'

const NAV_ITEMS = [
  { id: 'chat', label: 'Ask AI', icon: MessageSquare },
  { id: 'dashboard', label: 'Dashboard', icon: BarChart3 },
]

function Sidebar({ active, setActive }) {
  const { user, logout } = useAuth()
  return (
    <aside className="w-16 lg:w-56 flex-shrink-0 bg-ink-900 border-r border-ink-800 flex flex-col py-4">
      {/* Logo */}
      <div className="px-4 mb-8 flex items-center gap-3">
        <div className="w-8 h-8 rounded-lg bg-gold-500 flex items-center justify-center flex-shrink-0">
          <Film className="w-4 h-4 text-ink-950" />
        </div>
        <span className="font-display text-lg text-white hidden lg:block">CineWise</span>
      </div>

      {/* Nav */}
      <nav className="flex-1 px-2 space-y-1">
        {NAV_ITEMS.map(({ id, label, icon: Icon }) => (
          <button key={id}
            onClick={() => setActive(id)}
            className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl transition-all text-left
              ${active === id
                ? 'bg-gold-500/10 text-gold-400 border border-gold-500/20'
                : 'text-ink-600 hover:text-white hover:bg-ink-800'}`}
          >
            <Icon className="w-4 h-4 flex-shrink-0" />
            <span className="font-body text-sm hidden lg:block">{label}</span>
          </button>
        ))}
      </nav>

      {/* Data sources indicator */}
      <div className="px-3 mb-4 hidden lg:block">
        <div className="bg-ink-800 rounded-xl p-3 space-y-2">
          <p className="text-xs font-body text-ink-600 uppercase tracking-wider mb-2">Data Sources</p>
          <div className="flex items-center gap-2">
            <Database className="w-3 h-3 text-cyan-400" />
            <span className="text-xs font-mono text-ink-600">SQL Database</span>
            <div className="ml-auto w-1.5 h-1.5 bg-emerald-400 rounded-full" />
          </div>
          <div className="flex items-center gap-2">
            <FileText className="w-3 h-3 text-gold-400" />
            <span className="text-xs font-mono text-ink-600">5 PDF Docs</span>
            <div className="ml-auto w-1.5 h-1.5 bg-emerald-400 rounded-full" />
          </div>
          <div className="flex items-center gap-2">
            <BarChart3 className="w-3 h-3 text-rose-400" />
            <span className="text-xs font-mono text-ink-600">6 CSV Files</span>
            <div className="ml-auto w-1.5 h-1.5 bg-emerald-400 rounded-full" />
          </div>
        </div>
      </div>

      {/* User */}
      <div className="px-3 border-t border-ink-800 pt-4">
        <div className="flex items-center gap-2 mb-2 px-1">
          <div className="w-6 h-6 rounded-full bg-gold-500 flex items-center justify-center text-xs font-bold text-ink-950 flex-shrink-0">
            {user?.username?.[0]?.toUpperCase()}
          </div>
          <div className="hidden lg:block min-w-0">
            <p className="text-xs font-body text-white truncate">{user?.username}</p>
            <p className="text-xs font-mono text-ink-600">{user?.role}</p>
          </div>
        </div>
        <div className="hidden lg:flex items-center gap-1 text-xs text-emerald-400 font-mono px-1 mb-3">
          <ShieldCheck className="w-3 h-3" /> Secure session
        </div>
        <button onClick={logout}
          className="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-ink-600 hover:text-rose-400 hover:bg-rose-500/10 transition-all">
          <LogOut className="w-3.5 h-3.5 flex-shrink-0" />
          <span className="text-xs font-body hidden lg:block">Sign out</span>
        </button>
      </div>
    </aside>
  )
}

export default function App() {
  const { user } = useAuth()
  const [activeTab, setActiveTab] = useState('chat')

  if (!user) return <LoginPage />

  return (
    <div className="h-screen bg-ink-950 flex overflow-hidden font-body">
      <Sidebar active={activeTab} setActive={setActiveTab} />

      <main className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Header */}
        <header className="h-14 border-b border-ink-800 flex items-center px-6 gap-4 flex-shrink-0">
          <h1 className="font-display text-lg text-white">
            {activeTab === 'chat' ? 'AI Analytics Assistant' : 'Analytics Dashboard'}
          </h1>
          <div className="ml-auto flex items-center gap-2">
            <span className="text-xs font-mono text-ink-600 hidden sm:block">
              {new Date().toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}
            </span>
            <div className="h-4 w-px bg-ink-800" />
            <span className="text-xs font-mono text-emerald-400 flex items-center gap-1">
              <span className="w-1.5 h-1.5 bg-emerald-400 rounded-full animate-pulse" />
              Live
            </span>
          </div>
        </header>

        {/* Content */}
        <div className="flex-1 overflow-hidden p-5">
          {activeTab === 'chat' && <ChatPanel />}
          {activeTab === 'dashboard' && <DashboardPanel />}
        </div>
      </main>
    </div>
  )
}
