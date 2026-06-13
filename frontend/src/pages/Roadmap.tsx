import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { fetchTopics, type SDTopic } from '../api'

const PARTS: Record<number, { label: string; colorClass: string }> = {
  1: { label: 'Part I — Foundations of Data Systems', colorClass: 'part-1' },
  2: { label: 'Part II — Distributed Data', colorClass: 'part-2' },
  3: { label: 'Part III — Derived Data', colorClass: 'part-3' },
}

function statusClass(topic: SDTopic): string {
  if (topic.completed) return 'topic-card--done'
  if (topic.lessons_completed > 0) return 'topic-card--started'
  return ''
}

function StatusBadge({ topic }: { topic: SDTopic }) {
  if (topic.completed) {
    return <span className="status-badge status-badge--done">✓ {topic.lessons_completed}/{topic.lesson_count}</span>
  }
  if (topic.lessons_completed > 0) {
    return <span className="status-badge status-badge--started">{topic.lessons_completed}/{topic.lesson_count}</span>
  }
  return <span className="status-badge status-badge--new">New</span>
}

export function Roadmap() {
  const [topics, setTopics] = useState<SDTopic[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false
    fetchTopics()
      .then((d) => { if (!cancelled) setTopics(d.topics) })
      .catch((e) => { if (!cancelled) setError(e instanceof Error ? e.message : 'Failed to load') })
      .finally(() => { if (!cancelled) setLoading(false) })
    return () => { cancelled = true }
  }, [])

  const byPart = (part: number) => topics.filter((t) => t.part_num === part)
  const totalCompleted = topics.filter((t) => t.completed).length

  if (loading) return <div className="page"><p className="muted">Loading roadmap…</p></div>
  if (error) return <div className="page"><p className="error-msg">{error}</p></div>

  return (
    <div className="page">
      <div className="roadmap-header">
        <h1 className="page-title">System Design Roadmap</h1>
        <p className="lede">
          Master distributed systems through{' '}
          <em>Designing Data-Intensive Applications</em> by Martin Kleppmann.
          Each chapter is a short series of lessons — read the intuition, then
          answer a few questions. Finish every lesson to complete the chapter.
        </p>
        {topics.length > 0 && (
          <div className="progress-summary">
            <div className="progress-track">
              <div
                className="progress-fill"
                style={{ width: `${(totalCompleted / topics.length) * 100}%` }}
              />
            </div>
            <span className="progress-label">
              {totalCompleted} / {topics.length} chapters complete
            </span>
          </div>
        )}
      </div>

      {[1, 2, 3].map((part) => {
        const partTopics = byPart(part)
        if (!partTopics.length) return null
        const { label, colorClass } = PARTS[part]
        return (
          <section key={part} className={`roadmap-section roadmap-section--${colorClass}`}>
            <h2 className="section-label">{label}</h2>
            <div className="topic-list">
              {partTopics.map((topic, idx) => (
                <div key={topic.slug}>
                  <Link
                    to={`/chapter/${topic.slug}`}
                    className={`topic-card ${statusClass(topic)}`}
                  >
                    <div className="topic-card-left">
                      <span className="chapter-badge">Ch. {topic.chapter_num}</span>
                      <div className="topic-card-text">
                        <span className="topic-title">{topic.title}</span>
                        <span className="topic-desc">{topic.description}</span>
                      </div>
                    </div>
                    <div className="topic-card-right">
                      <StatusBadge topic={topic} />
                      <span className="topic-cta">
                        {topic.lessons_completed > 0 ? 'Continue →' : 'Start →'}
                      </span>
                    </div>
                  </Link>
                  {idx < partTopics.length - 1 && (
                    <div className="connector" aria-hidden="true">↓</div>
                  )}
                </div>
              ))}
            </div>
            {part < 3 && <div className="part-connector" aria-hidden="true">↓</div>}
          </section>
        )
      })}
    </div>
  )
}
