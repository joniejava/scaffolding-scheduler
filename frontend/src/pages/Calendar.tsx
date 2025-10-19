import { useEffect, useState } from 'react'
import FullCalendar from '@fullcalendar/react'
import resourceTimelinePlugin from '@fullcalendar/resource-timeline'
import dayGridPlugin from '@fullcalendar/daygrid'
import interactionPlugin from '@fullcalendar/interaction'
import { API_URL } from '../lib/api'

// (CSS is via CDN links already in index.html)

type FCEvent = { id: string; title: string; start: string; end: string; resourceId?: string }

export default function CalendarPage() {
  const [events, setEvents] = useState<FCEvent[]>([])
  const [resources, setResources] = useState<{id: string; title: string}[]>([
    { id: 'unassigned', title: 'Unassigned' },
    { id: 'Crew A', title: 'Crew A' },
    { id: 'Crew B', title: 'Crew B' },
  ])

  async function load() {
    const now = new Date()
    const from = new Date(now.getFullYear(), now.getMonth(), now.getDate() - 14, 0, 0)
    const to   = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 14, 23, 59)
    const fmt = (d: Date) =>
      d.toLocaleString('en-GB', { hour12: false }).replace(',', '')
    const res = await fetch(`${API_URL}/phases?from_dt=${encodeURIComponent(fmt(from))}&to_dt=${encodeURIComponent(fmt(to))}`)
    const data = await res.json()
    setEvents(data.events || [])
  }

  useEffect(() => { load() }, [])

  return (
    <FullCalendar
      plugins={[resourceTimelinePlugin, dayGridPlugin, interactionPlugin]}
      initialView="resourceTimelineWeek"
      height="auto"
      resources={resources}
      events={events}
    />
  )
}
