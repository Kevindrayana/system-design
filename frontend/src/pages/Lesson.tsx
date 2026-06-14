import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import ReactMarkdown from 'react-markdown'
import {
  completeLesson,
  fetchLesson,
  submitAnswer,
  type SDLesson,
} from '../api'

type Feedback = {
  correct: boolean
  correct_choice_id: number
  explanation: string
}

export function Lesson() {
  const { slug } = useParams<{ slug: string }>()

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [lesson, setLesson] = useState<SDLesson | null>(null)
  const [index, setIndex] = useState(0)
  const [selected, setSelected] = useState<number | null>(null)
  const [feedback, setFeedback] = useState<Feedback | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [done, setDone] = useState(false)
  const completionSaved = useRef(false)

  const total = lesson?.questions.length ?? 0
  const q = lesson?.questions[index]
  // Once a question is answered correctly it locks; wrong answers let you retry.
  const locked = feedback?.correct === true

  const load = useCallback(async () => {
    if (!slug) return
    setLoading(true)
    setError(null)
    setIndex(0)
    setSelected(null)
    setFeedback(null)
    setSubmitting(false)
    setDone(false)
    completionSaved.current = false
    try {
      const data = await fetchLesson(slug)
      setLesson(data)
      // A lesson with no questions is complete just by reading it.
      if (data.questions.length === 0) setDone(true)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to load lesson')
    } finally {
      setLoading(false)
    }
  }, [slug])

  useEffect(() => { void load() }, [load])

  useEffect(() => {
    if (!done || completionSaved.current || !slug) return
    completionSaved.current = true
    void completeLesson(slug)
  }, [done, slug])

  const handleSelect = useCallback(async (choiceId: number) => {
    if (!slug || !q || locked || submitting) return
    setSelected(choiceId)
    setFeedback(null)
    setSubmitting(true)
    try {
      const res = await submitAnswer(slug, q.id, choiceId)
      setFeedback({
        correct: res.correct,
        correct_choice_id: res.correct_choice_id,
        explanation: res.explanation,
      })
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Error submitting answer')
    } finally {
      setSubmitting(false)
    }
  }, [slug, q, locked, submitting])

  const advance = useCallback(() => {
    if (index + 1 >= total) {
      setDone(true)
    } else {
      setIndex((i) => i + 1)
      setSelected(null)
      setFeedback(null)
    }
  }, [index, total])

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (!q) return
      const num = parseInt(e.key)
      if (!isNaN(num) && num >= 1 && num <= q.choices.length && !locked) {
        void handleSelect(q.choices[num - 1].id)
      }
      if ((e.key === 'Enter' || e.key === ' ') && locked) {
        e.preventDefault()
        advance()
      }
    }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [q, locked, handleSelect, advance])

  if (loading) return <div className="page"><p className="muted">Loading lesson…</p></div>

  if (error) {
    return (
      <div className="page">
        <p className="error-msg">{error}</p>
        <Link to="/" className="btn btn--secondary">← Back to roadmap</Link>
      </div>
    )
  }

  if (!lesson) return null

  const chapterLink = `/chapter/${lesson.topic_slug}`

  return (
    <div className="page">
      <div className="quiz-header">
        <Link to={chapterLink} className="back-link">← {lesson.topic_title}</Link>
        {total > 0 && !done && <span className="quiz-counter">{index + 1} / {total}</span>}
      </div>

      <div className="lesson-layout">
        <div className="lesson-content">
          <h1 className="lesson-title">{lesson.title}</h1>
          <ReactMarkdown>{lesson.content}</ReactMarkdown>
        </div>

        <div className="lesson-exercise">
          {done ? (
            <div className="results">
              <div className="results-icon results-icon--pass">✓</div>
              <h2 className="results-title">{lesson.title}</h2>
              <p className="results-msg results-msg--pass">Lesson complete!</p>
              <div className="results-actions">
                {lesson.next_lesson_slug
                  ? <Link to={`/lesson/${lesson.next_lesson_slug}`} className="btn btn--primary">Next lesson →</Link>
                  : <Link to={chapterLink} className="btn btn--primary">Finish chapter →</Link>}
                <Link to={chapterLink} className="btn btn--secondary">Back to chapter</Link>
              </div>
            </div>
          ) : (
            <>
              {total > 0 && (
                <div className="quiz-progress-track">
                  <div className="quiz-progress-fill" style={{ width: `${(index / total) * 100}%` }} />
                </div>
              )}

              {q && (
                <div className="question-card">
                  <p className="question-prompt">{q.prompt}</p>

                  <ol className="choices" type="A">
                    {q.choices.map((choice, i) => {
                      let cls = 'choice'
                      // Reveal the correct answer only once locked (answered correctly);
                      // a wrong pick is marked red but the answer stays hidden for retry.
                      if (locked && choice.id === feedback?.correct_choice_id) {
                        cls += ' choice--correct'
                      } else if (!locked && feedback && !feedback.correct && choice.id === selected) {
                        cls += ' choice--wrong'
                      } else if (!feedback && choice.id === selected) {
                        cls += ' choice--selected'
                      }
                      return (
                        <li key={choice.id}>
                          <button className={cls} disabled={locked} onClick={() => void handleSelect(choice.id)}>
                            <span className="choice-key">{i + 1}</span>
                            {choice.text}
                          </button>
                        </li>
                      )
                    })}
                  </ol>

                  {feedback && !feedback.correct && (
                    <div className="explanation explanation--wrong">
                      <p className="explanation-verdict">✗ Not quite — try again</p>
                    </div>
                  )}

                  {feedback && feedback.correct && (
                    <div className="explanation explanation--correct">
                      <p className="explanation-verdict">✓ Correct</p>
                      {feedback.explanation && (
                        <p className="explanation-text">{feedback.explanation}</p>
                      )}
                      <button className="btn btn--primary" onClick={advance}>
                        {index + 1 >= total ? 'Finish lesson' : 'Next →'}
                        <span className="kbd-hint">(Enter)</span>
                      </button>
                    </div>
                  )}
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  )
}
