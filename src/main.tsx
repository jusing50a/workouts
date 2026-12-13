import { createRoot } from 'react-dom/client'
import App, { prepareActivities } from './App'

const root = createRoot(document.getElementById('root')!)
root.render(<p>正在载入活动…</p>)
fetch(import.meta.env.BASE_URL + 'activities.json', { cache: 'no-store' })
  .then(response => {
    if (!response.ok) throw new Error('Activity data unavailable')
    return response.json()
  })
  .then(rows => root.render(<App activities={prepareActivities(rows)} />))
  .catch(() => root.render(<p>活动暂时无法加载，请刷新页面重试。</p>))
