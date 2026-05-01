import { useState, useEffect } from 'react'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  RadarChart, PolarGrid, PolarAngleAxis, Radar,
  PieChart, Pie, Cell, Legend,
} from 'recharts'
import { analyticsApi } from '../lib/api'
import { TrendingUp, MapPin, Megaphone, Star, RefreshCw } from 'lucide-react'

const CHART_COLORS = ['#f0c060', '#22d3ee', '#34d399', '#fb7185', '#a78bfa', '#f97316']

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-ink-900 border border-ink-700 rounded-xl px-3 py-2 shadow-xl">
      <p className="text-xs font-mono text-ink-600 mb-1">{label}</p>
      {payload.map((p, i) => (
        <p key={i} className="text-sm font-body" style={{ color: p.color }}>
          {p.name}: <span className="font-semibold">{typeof p.value === 'number' ? p.value.toLocaleString() : p.value}</span>
        </p>
      ))}
    </div>
  )
}

function Section({ title, icon: Icon, children, loading }) {
  return (
    <div className="bg-ink-900 border border-ink-800 rounded-2xl p-5">
      <div className="flex items-center gap-2 mb-4">
        <Icon className="w-4 h-4 text-gold-400" />
        <h3 className="font-display text-sm text-white">{title}</h3>
        {loading && <RefreshCw className="w-3 h-3 text-ink-600 animate-spin ml-auto" />}
      </div>
      {children}
    </div>
  )
}

export default function DashboardPanel() {
  const [topMovies, setTopMovies] = useState([])
  const [genres, setGenres] = useState([])
  const [cities, setCities] = useState([])
  const [channels, setChannels] = useState([])
  const [sentiment, setSentiment] = useState([])
  const [loadingStates, setLoadingStates] = useState({})

  const load = async (key, fn, setter) => {
    setLoadingStates(s => ({ ...s, [key]: true }))
    try {
      const { data } = await fn()
      setter(data.data || [])
    } catch (e) {
      console.error(key, e)
    } finally {
      setLoadingStates(s => ({ ...s, [key]: false }))
    }
  }

  useEffect(() => {
    load('movies', () => analyticsApi.topMovies(2025, 8), setTopMovies)
    load('genres', analyticsApi.genrePerformance, setGenres)
    load('cities', () => analyticsApi.cityEngagement(), setCities)
    load('channels', () => analyticsApi.marketingChannels(2025), setChannels)
    load('sentiment', analyticsApi.sentiment, setSentiment)
  }, [])

  // Prepare sentiment pie data
  const sentimentPie = genres.map((g, i) => ({
    name: g.genre,
    value: g.total_views || 0,
    fill: CHART_COLORS[i % CHART_COLORS.length],
  }))

  const genreRadar = genres.map(g => ({
    genre: g.genre,
    'Completion %': g.avg_completion_pct || 0,
    'Avg Rating': ((g.avg_rating || 0) / 5) * 100,
  }))

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 h-full overflow-y-auto pb-4">

      {/* Top Movies */}
      <Section title="Top Movies by Views (2025)" icon={TrendingUp} loading={loadingStates.movies}>
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={topMovies} layout="vertical" margin={{ left: 0, right: 10 }}>
            <XAxis type="number" tick={{ fill: '#2e2e44', fontSize: 10, fontFamily: 'DM Sans' }} />
            <YAxis type="category" dataKey="title" width={90}
              tick={{ fill: '#9999bb', fontSize: 10, fontFamily: 'DM Sans' }} />
            <Tooltip content={<CustomTooltip />} />
            <Bar dataKey="total_views" fill="#f0c060" radius={[0, 4, 4, 0]} name="Views" />
          </BarChart>
        </ResponsiveContainer>
      </Section>

      {/* Genre Distribution */}
      <Section title="Genre View Share" icon={Star} loading={loadingStates.genres}>
        <ResponsiveContainer width="100%" height={220}>
          <PieChart>
            <Pie data={sentimentPie} cx="50%" cy="50%" innerRadius={50} outerRadius={90}
              dataKey="value" nameKey="name" paddingAngle={3}>
              {sentimentPie.map((entry, i) => (
                <Cell key={i} fill={entry.fill} stroke="transparent" />
              ))}
            </Pie>
            <Tooltip content={<CustomTooltip />} />
            <Legend iconType="circle" iconSize={8}
              formatter={(v) => <span style={{ color: '#9999bb', fontSize: 11, fontFamily: 'DM Sans' }}>{v}</span>} />
          </PieChart>
        </ResponsiveContainer>
      </Section>

      {/* City Engagement */}
      <Section title="City Engagement (Views)" icon={MapPin} loading={loadingStates.cities}>
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={cities.slice(0, 8)} margin={{ left: -10, right: 10 }}>
            <XAxis dataKey="city" tick={{ fill: '#9999bb', fontSize: 10, fontFamily: 'DM Sans' }} />
            <YAxis tick={{ fill: '#2e2e44', fontSize: 10, fontFamily: 'DM Sans' }} />
            <Tooltip content={<CustomTooltip />} />
            <Bar dataKey="total_views" fill="#22d3ee" radius={[4, 4, 0, 0]} name="Views" />
          </BarChart>
        </ResponsiveContainer>
      </Section>

      {/* Marketing Channels */}
      <Section title="Marketing Spend by Channel (2025)" icon={Megaphone} loading={loadingStates.channels}>
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={channels} margin={{ left: -10, right: 10 }}>
            <XAxis dataKey="channel" tick={{ fill: '#9999bb', fontSize: 10, fontFamily: 'DM Sans' }} />
            <YAxis tick={{ fill: '#2e2e44', fontSize: 10 }}
              tickFormatter={v => `$${(v / 1000000).toFixed(1)}M`} />
            <Tooltip content={<CustomTooltip />}
              formatter={(v, n) => [`$${(v / 1000000).toFixed(2)}M`, n]} />
            <Bar dataKey="total_spend" fill="#34d399" radius={[4, 4, 0, 0]} name="Spend" />
          </BarChart>
        </ResponsiveContainer>
      </Section>

      {/* Genre Radar */}
      <Section title="Genre Quality Matrix" icon={Star} loading={loadingStates.genres}>
        <ResponsiveContainer width="100%" height={220}>
          <RadarChart data={genreRadar}>
            <PolarGrid stroke="#242433" />
            <PolarAngleAxis dataKey="genre"
              tick={{ fill: '#9999bb', fontSize: 10, fontFamily: 'DM Sans' }} />
            <Radar name="Completion %" dataKey="Completion %" stroke="#f0c060" fill="#f0c060" fillOpacity={0.2} />
            <Radar name="Rating (norm)" dataKey="Avg Rating" stroke="#22d3ee" fill="#22d3ee" fillOpacity={0.2} />
            <Legend formatter={(v) => <span style={{ color: '#9999bb', fontSize: 11 }}>{v}</span>} />
          </RadarChart>
        </ResponsiveContainer>
      </Section>

      {/* Rating completions table */}
      <Section title="Movie Performance Summary" icon={TrendingUp} loading={loadingStates.movies}>
        <div className="overflow-x-auto">
          <table className="w-full text-xs font-mono">
            <thead>
              <tr className="border-b border-ink-800">
                {['Title', 'Genre', 'Views', 'Completion', 'Rating'].map(h => (
                  <th key={h} className="text-left text-ink-600 pb-2 pr-3 font-medium">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {topMovies.slice(0, 7).map((m, i) => (
                <tr key={i} className="border-b border-ink-800/50">
                  <td className="py-2 pr-3 text-white truncate max-w-[100px]">{m.title}</td>
                  <td className="py-2 pr-3 text-ink-600">{m.genre}</td>
                  <td className="py-2 pr-3 text-cyan-400">{(m.total_views || 0).toLocaleString()}</td>
                  <td className="py-2 pr-3">
                    <span className={`${(m.completion_pct || 0) >= 60 ? 'text-emerald-400' : 'text-rose-400'}`}>
                      {m.completion_pct || 0}%
                    </span>
                  </td>
                  <td className="py-2 text-gold-400">{m.avg_rating || '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>
    </div>
  )
}
