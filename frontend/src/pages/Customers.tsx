import { useEffect, useState } from 'react'
import { API_URL } from '../lib/api'

type Customer = { id: number; name: string; billing_email?: string }

export default function Customers() {
  const [items, setItems] = useState<Customer[]>([])
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')

  async function load() {
    const res = await fetch(`${API_URL}/customers`)
    setItems(await res.json())
  }
  async function create(e: React.FormEvent) {
    e.preventDefault()
    const res = await fetch(`${API_URL}/customers`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ name, billing_email: email || undefined })
    })
    if (res.ok) { setName(''); setEmail(''); load() } else { alert('Create failed') }
  }

  useEffect(() => { load() }, [])
  return (
    <div style={{ padding: 16, maxWidth: 480 }}>
      <h2>Customers</h2>
      <form onSubmit={create} style={{ display: 'grid', gap: 8, gridTemplateColumns: '1fr 1fr auto', alignItems: 'center' }}>
        <input placeholder="Customer name" value={name} onChange={e => setName(e.target.value)} required />
        <input placeholder="Email (optional)" value={email} onChange={e => setEmail(e.target.value)} />
        <button type="submit">Add</button>
      </form>
      <ul>
        {items.map(c => <li key={c.id}>{c.name}{c.billing_email ? ` — ${c.billing_email}` : ''}</li>)}
      </ul>
    </div>
  )
}
