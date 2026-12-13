import { useState, type FormEvent } from 'react'
import { createRoot } from 'react-dom/client'
import { Activity, ArrowRight } from 'lucide-react'
import App, { prepareActivities } from './App'

function Dashboard() {
  const [rows, setRows] = useState<ReturnType<typeof prepareActivities> | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  async function unlock(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const code = String(new FormData(event.currentTarget).get('code')).trim()
    setBusy(true)
    setError('')
    try {
      const response = await fetch(import.meta.env.BASE_URL + 'activities.enc', {cache:'no-store'})
      if (!response.ok) throw new Error()
      const data = await response.arrayBuffer()
      const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(code), 'AES-GCM', false, ['decrypt'])
      const plain = await crypto.subtle.decrypt({ name: 'AES-GCM', iv: data.slice(0,12) }, key, data.slice(12))
      setRows(prepareActivities(JSON.parse(new TextDecoder().decode(plain))))
    } catch {
      setError('无法打开活动，请检查看板密码和网络连接。')
    } finally {
      setBusy(false)
    }
  }
  if (rows) return <App activities={rows} />
  return <main className="min-h-screen grid place-items-center px-5 bg-[#0d1117] text-white">
    <form onSubmit={unlock} className="w-full max-w-sm rounded-2xl border border-[#30363d] bg-[#161b22] p-8 shadow-xl">
      <div className="flex items-center gap-2 text-sm font-semibold tracking-wider"><Activity className="text-purple-400" /> WORKOUT.LOG</div>
      <h1 className="mt-8 mb-2 text-2xl font-bold">我的运动记录</h1>
      <p className="text-sm text-slate-400">输入看板密码，在本机解密运动数据。</p>
      <input className="w-full my-5 rounded-lg border border-slate-600 px-3 py-3 bg-[#0d1117] focus:outline-purple-400" name="code" aria-label="看板密码" placeholder="看板密码" type="password" autoComplete="current-password" required />
      <button className="w-full flex items-center justify-center gap-2 rounded-lg py-3 bg-purple-600 hover:bg-purple-500 disabled:opacity-60" disabled={busy}>{busy ? '正在解密…' : '打开看板'}<ArrowRight size={17}/></button>
      {error && <p role="alert" className="mt-4 text-sm text-rose-300">{error}</p>}
    </form>
  </main>
}
createRoot(document.getElementById('root')!).render(<Dashboard />)
