import { useState } from 'react'
import { useAuth } from '../hooks/useAuth'
import { Film, Lock, User, Zap } from 'lucide-react'

export default function LoginPage() {
  const { login, loading, error } = useAuth()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    login(username, password)
  }

  const quickLogin = (u, p) => { setUsername(u); setPassword(p); login(u, p) }

  return (
    <div className="min-h-screen bg-ink-950 flex items-center justify-center p-4">
      {/* Background grid */}
      <div className="absolute inset-0 opacity-5"
        style={{ backgroundImage: 'linear-gradient(#f0c06020 1px, transparent 1px), linear-gradient(90deg, #f0c06020 1px, transparent 1px)', backgroundSize: '40px 40px' }} />

      <div className="relative w-full max-w-md">
        {/* Logo */}
        <div className="text-center mb-10">
          <div className="inline-flex items-center gap-3 mb-4">
            <div className="w-12 h-12 rounded-xl bg-gold-500 flex items-center justify-center">
              <Film className="w-6 h-6 text-ink-950" />
            </div>
            <span className="font-display text-3xl text-white tracking-tight">CineWise</span>
          </div>
          <p className="text-ink-600 font-body text-sm uppercase tracking-widest">Internal Analytics Platform</p>
        </div>

        {/* Card */}
        <div className="bg-ink-900 border border-ink-700 rounded-2xl p-8 shadow-2xl">
          <h2 className="font-display text-xl text-white mb-1">Sign In</h2>
          <p className="text-ink-600 text-sm font-body mb-8">Access is restricted to authorized personnel only.</p>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-body font-medium text-ink-600 uppercase tracking-wider mb-2">
                Username
              </label>
              <div className="relative">
                <User className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-ink-600" />
                <input
                  type="text"
                  value={username}
                  onChange={e => setUsername(e.target.value)}
                  placeholder="analyst"
                  className="w-full bg-ink-800 border border-ink-700 rounded-xl pl-10 pr-4 py-3 text-white font-body text-sm placeholder-ink-600 focus:outline-none focus:border-gold-500 transition-colors"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-body font-medium text-ink-600 uppercase tracking-wider mb-2">
                Password
              </label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-ink-600" />
                <input
                  type="password"
                  value={password}
                  onChange={e => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full bg-ink-800 border border-ink-700 rounded-xl pl-10 pr-4 py-3 text-white font-body text-sm placeholder-ink-600 focus:outline-none focus:border-gold-500 transition-colors"
                />
              </div>
            </div>

            {error && (
              <div className="bg-rose-500/10 border border-rose-500/30 rounded-lg p-3 text-rose-400 text-sm font-body">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading || !username || !password}
              className="w-full bg-gold-500 hover:bg-gold-400 disabled:opacity-40 disabled:cursor-not-allowed text-ink-950 font-body font-semibold rounded-xl py-3 transition-colors"
            >
              {loading ? 'Signing in…' : 'Sign In'}
            </button>
          </form>

          {/* Quick access for demo */}
          <div className="mt-6 pt-6 border-t border-ink-700">
            <p className="text-xs text-ink-600 font-body mb-3 flex items-center gap-2">
              <Zap className="w-3 h-3" /> Demo quick access
            </p>
            <div className="flex gap-2">
              <button
                onClick={() => quickLogin('analyst', 'demo1234')}
                className="flex-1 text-xs font-body bg-ink-800 hover:bg-ink-700 border border-ink-700 text-gold-400 rounded-lg py-2 transition-colors"
              >
                analyst / demo1234
              </button>
              <button
                onClick={() => quickLogin('admin', 'admin1234')}
                className="flex-1 text-xs font-body bg-ink-800 hover:bg-ink-700 border border-ink-700 text-cyan-400 rounded-lg py-2 transition-colors"
              >
                admin / admin1234
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
