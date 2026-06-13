import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { fetchChapter, type SDChapter } from '../api'

export function Chapter() {
  const { slug } = useParams<{ slug: string }>()
  const [data, setData] = useState<SDChapter | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!slug) return
    let cancelled = false
    setLoading(true)
    setError(null)
    fetchChapter(slug)
      .then((d) => { if (!cancelled) setData(d) })
      .catch((e) => { if (!cancelled) setError(e instanceof Error ? e.message : 'Failed to load') })
      .finally(() => { if (!cancelled) setLoading(false) })
    return () => { cancelled = true }
  }, [slug])

  if (loading) return <div className="page"><p className="muted">Loading chapter…</p></div>
  if (error) {
    return (
      <div className="page">
        <p className="error-msg">{error}</p>
        <Link to="/" className="btn btn--secondary">← Back to roadmap</Link>
      </div>
    )
  }
  if (!data) return null

  const { topic, lessons } = data
  const completed = lessons.filter((l) => l.completed).length

  return (
    <div className="page">
      <div className="quiz-header">
        <Link to="/" className="back-link">← Roadmap</Link>
        <span className="quiz-counter">{completed} / {lessons.length} lessons</span>
      </div>

      <div className="roadmap-header">
        <span className="chapter-badge">Ch. {topic.chapter_num}</span>
        <h1 className="page-title">{topic.title}</h1>
        <p className="lede">{topic.description}</p>
        {lessons.length > 0 && (
          <div className="progress-summary">
            <div className="progress-track">
              <div
                className="progress-fill"
                style={{ width: `${(completed / lessons.length) * 100}%` }}
              />
            </div>
            <span className="progress-label">{completed} / {lessons.length} lessons complete</span>
          </div>
        )}
      </div>

      <div className="topic-list">
        {lessons.map((lesson, idx) => (
          <div key={lesson.slug}>
            <Link
              to={`/lesson/${lesson.slug}`}
              className={`topic-card ${lesson.completed ? 'topic-card--done' : ''}`}
            >
              <div className="topic-card-left">
                <span className="chapter-badge">{idx + 1}</span>
                <div className="topic-card-text">
                  <span className="topic-title">{lesson.title}</span>
                  <span className="topic-desc">
                    {lesson.question_count} question{lesson.question_count === 1 ? '' : 's'}
                  </span>
                </div>
              </div>
              <div className="topic-card-right">
                {lesson.completed
                  ? <span className="status-badge status-badge--done">✓ Done</span>
                  : <span className="status-badge status-badge--new">Learn</span>}
                <span className="topic-cta">{lesson.completed ? 'Review →' : 'Start →'}</span>
              </div>
            </Link>
            {idx < lessons.length - 1 && (
              <div className="connector" aria-hidden="true">↓</div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
