import { useEffect, useState } from 'react'

const TOKEN_KEY = 'jwt'

// Read the payload of a JWT (the middle part). Only for display: the server checks the signature.
function decodeJwt(token) {
  try {
    const part = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')
    return JSON.parse(atob(part))
  } catch {
    return null
  }
}

function timeAgo(iso) {
  // The API sends UTC without a zone marker.
  const then = new Date(iso.endsWith('Z') ? iso : iso + 'Z')
  const s = Math.round((Date.now() - then) / 1000)
  if (s < 60) return 'just now'
  if (s < 3600) return `${Math.floor(s / 60)}m ago`
  if (s < 86400) return `${Math.floor(s / 3600)}h ago`
  return then.toLocaleDateString()
}

function Avatar({ email }) {
  return <span className="avatar">{(email || '?')[0].toUpperCase()}</span>
}

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_KEY))
  const [user, setUser] = useState(null)
  const [posts, setPosts] = useState(null)
  const [log, setLog] = useState([])
  const [toast, setToast] = useState(null)
  const [devOpen, setDevOpen] = useState(false)

  function notify(type, text) {
    setToast({ type, text })
    setTimeout(() => setToast(null), 3500)
  }

  // Every API call goes through here, so each one shows up in the request log.
  async function api(method, path, { body, form, auth = true } = {}) {
    const headers = {}
    if (auth && token) headers.Authorization = `Bearer ${token}`
    let payload
    if (form) payload = form
    else if (body) {
      headers['Content-Type'] = 'application/json'
      payload = JSON.stringify(body)
    }
    const res = await fetch(`/api${path}`, { method, headers, body: payload })
    const data = await res.json().catch(() => null)
    setLog((l) => [
      { time: new Date().toLocaleTimeString(), method, path, status: res.status, sentToken: !!headers.Authorization, data },
      ...l,
    ].slice(0, 30))
    if (res.status === 401 && auth) logout('Your session expired. Log in again.')
    if (!res.ok) throw new Error(typeof data?.detail === 'string' ? data.detail : JSON.stringify(data?.detail))
    return data
  }

  function logout(reason) {
    localStorage.removeItem(TOKEN_KEY)
    setToken(null)
    setUser(null)
    setPosts(null)
    if (reason) notify('error', reason)
  }

  async function loadFeed() {
    const data = await api('GET', '/feed')
    setPosts(data.posts)
  }

  useEffect(() => {
    if (!token) return
    api('GET', '/users/me').then(setUser).then(loadFeed).catch(() => {})
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token])

  async function deletePost(p) {
    if (!confirm('Delete this post? This cannot be undone.')) return
    try {
      await api('DELETE', `/post/${p.id}`)
      setPosts((ps) => ps.filter((x) => x.id !== p.id))
      notify('ok', 'Post deleted')
    } catch (e) {
      notify('error', e.message)
    }
  }

  const devPanel = devOpen && <DevPanel token={token} log={log} onClose={() => setDevOpen(false)} />
  const toastEl = toast && <div className={`toast ${toast.type}`}>{toast.text}</div>

  if (!token) {
    return (
      <>
        <AuthScreen api={api} notify={notify} onToken={(t) => { localStorage.setItem(TOKEN_KEY, t); setToken(t) }} onDev={() => setDevOpen(true)} />
        {devPanel}
        {toastEl}
      </>
    )
  }

  return (
    <>
      <nav className="topbar">
        <div className="brand">Posts</div>
        <div className="nav-right">
          <button className="ghost" onClick={() => setDevOpen(!devOpen)}>Dev panel</button>
          {user && <span className="me"><Avatar email={user.email} />{user.email}</span>}
          <button className="ghost" onClick={() => logout()}>Log out</button>
        </div>
      </nav>

      <main className="feed">
        <Composer api={api} user={user} notify={notify} onPosted={loadFeed} />

        {posts === null && <p className="empty">Loading posts…</p>}
        {posts?.length === 0 && <p className="empty">No posts yet. Share your first one above.</p>}

        {posts?.map((p) => (
          <article key={p.id} className="post">
            <div className="post-head">
              <Avatar email={p.owner_email} />
              <div>
                <div className="post-author">{p.owner_email ?? 'Unknown user'}</div>
                <div className="post-time">{timeAgo(p.created_at)}</div>
              </div>
              {(p.is_owner || !p.owner_email) && (
                <button className="icon danger" title="Delete post" onClick={() => deletePost(p)}>Delete</button>
              )}
            </div>
            <Media post={p} />
            {p.caption && <p className="post-caption"><b>{p.owner_email?.split('@')[0] ?? 'unknown'}</b> {p.caption}</p>}
          </article>
        ))}
      </main>
      {devPanel}
      {toastEl}
    </>
  )
}

function Media({ post }) {
  const [broken, setBroken] = useState(false)
  if (broken || !post.url?.startsWith('http')) return <div className="media missing">Image unavailable</div>
  return post.filetype === 'video'
    ? <video className="media" src={post.url} controls onError={() => setBroken(true)} />
    : <img className="media" src={post.url} alt={post.caption || 'Post image'} onError={() => setBroken(true)} />
}

function Composer({ api, user, notify, onPosted }) {
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState(null)
  const [caption, setCaption] = useState('')
  const [busy, setBusy] = useState(false)

  function pick(f) {
    setFile(f)
    setPreview(f ? URL.createObjectURL(f) : null)
  }

  async function submit(e) {
    e.preventDefault()
    if (!file) return
    setBusy(true)
    const form = new FormData()
    form.append('file', file)
    form.append('caption', caption)
    try {
      await api('POST', '/upload', { form })
      notify('ok', 'Posted')
      setCaption('')
      pick(null)
      onPosted()
    } catch (err) {
      notify('error', err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <form className="composer" onSubmit={submit}>
      <div className="composer-row">
        <Avatar email={user?.email} />
        <input placeholder="Write a caption…" value={caption} onChange={(e) => setCaption(e.target.value)} />
      </div>
      {preview && (
        <div className="preview">
          {file.type.startsWith('video/') ? <video src={preview} controls /> : <img src={preview} alt="Preview" />}
          <button type="button" className="remove" onClick={() => pick(null)} aria-label="Remove file">×</button>
        </div>
      )}
      <div className="composer-actions">
        <label className="file-btn">
          {file ? 'Change photo/video' : 'Add photo/video'}
          <input type="file" accept="image/*,video/*" hidden onChange={(e) => pick(e.target.files[0] ?? null)} />
        </label>
        <button disabled={!file || busy}>{busy ? 'Posting…' : 'Post'}</button>
      </div>
    </form>
  )
}

function AuthScreen({ api, notify, onToken, onDev }) {
  const [mode, setMode] = useState('login')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(e) {
    e.preventDefault()
    setBusy(true)
    try {
      if (mode === 'register') {
        await api('POST', '/auth/register', { body: { email, password }, auth: false })
      }
      // The login endpoint takes a form with "username" (the email) and "password".
      const form = new URLSearchParams({ username: email, password })
      const data = await api('POST', '/auth/jwt/login', { form, auth: false })
      onToken(data.access_token)
    } catch (err) {
      notify('error', {
        LOGIN_BAD_CREDENTIALS: 'Wrong email or password.',
        REGISTER_USER_ALREADY_EXISTS: 'That email is already registered. Log in instead.',
      }[err.message] ?? err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="auth">
      <form className="auth-card" onSubmit={submit}>
        <h1 className="brand big">Posts</h1>
        <p className="sub">{mode === 'login' ? 'Log in to see the feed.' : 'Create an account to start posting.'}</p>
        <input type="email" placeholder="Email" required value={email} onChange={(e) => setEmail(e.target.value)} />
        <input type="password" placeholder="Password" required minLength={3} value={password} onChange={(e) => setPassword(e.target.value)} />
        <button disabled={busy}>{busy ? 'Please wait…' : mode === 'login' ? 'Log in' : 'Sign up'}</button>
        <p className="switch">
          {mode === 'login' ? "Don't have an account? " : 'Already have an account? '}
          <button type="button" className="link" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>
            {mode === 'login' ? 'Sign up' : 'Log in'}
          </button>
        </p>
      </form>
      <button className="link dev-link" onClick={onDev}>Dev panel</button>
    </div>
  )
}

function DevPanel({ token, log, onClose }) {
  const payload = token ? decodeJwt(token) : null
  const [now, setNow] = useState(Date.now())
  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), 1000)
    return () => clearInterval(id)
  }, [])
  const secondsLeft = payload?.exp ? Math.max(0, Math.round(payload.exp - now / 1000)) : null

  return (
    <aside className="drawer">
      <div className="drawer-head">
        <h2>Dev panel</h2>
        <button className="ghost" onClick={onClose}>Close</button>
      </div>

      <h3>JWT</h3>
      {token ? (
        <>
          <p className="hint">Sent on every request as <code>Authorization: Bearer &lt;token&gt;</code></p>
          <code className="token">{token}</code>
          <pre>{JSON.stringify(payload, null, 2)}</pre>
          {secondsLeft !== null && <p className="hint">Expires in <b>{Math.floor(secondsLeft / 60)}m {secondsLeft % 60}s</b></p>}
        </>
      ) : <p className="hint">Not logged in: no token.</p>}

      <h3>Requests</h3>
      {log.length === 0 && <p className="hint">API calls will appear here.</p>}
      <ul className="log">
        {log.map((r, i) => (
          <li key={i}>
            <div className="log-line">
              <span className={`status s${String(r.status)[0]}`}>{r.status}</span>
              <b>{r.method}</b> <span className="path">{r.path}</span>
              <span className="hint">{r.time}</span>
            </div>
            <div className="hint">{r.sentToken ? 'Token sent' : 'No token'} · {JSON.stringify(r.data)?.slice(0, 80)}</div>
          </li>
        ))}
      </ul>
    </aside>
  )
}
