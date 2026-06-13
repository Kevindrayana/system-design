const base =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, '') ?? 'http://127.0.0.1:5000'

const USER_ID_KEY = 'sd-user-id'

function getUserId(): string {
  if (typeof window === 'undefined') return 'anonymous'
  const existing = window.localStorage.getItem(USER_ID_KEY)
  if (existing) return existing
  const next =
    typeof window.crypto?.randomUUID === 'function'
      ? window.crypto.randomUUID()
      : `user-${Date.now()}-${Math.random().toString(16).slice(2)}`
  window.localStorage.setItem(USER_ID_KEY, next)
  return next
}

function withUser(headers?: HeadersInit): HeadersInit {
  return { ...(headers ?? {}), 'X-User-Id': getUserId() }
}

async function parseJson<T>(res: Response): Promise<T> {
  const text = await res.text()
  let data: unknown
  try {
    data = text ? JSON.parse(text) : {}
  } catch {
    throw new Error(`Invalid JSON (${res.status})`)
  }
  if (!res.ok) {
    const err = (data as { error?: string })?.error ?? res.statusText
    throw new Error(err)
  }
  return data as T
}

export interface SDTopic {
  id: number
  slug: string
  title: string
  description: string
  chapter_num: number
  part_num: number
  position_order: number
  prerequisites: string
  score: number
  total: number
  completed: boolean
  last_attempted: string | null
  question_count: number
}

export interface SDQuestion {
  question_index: number
  prompt: string
  choices: string[]
}

export async function fetchTopics() {
  const res = await fetch(`${base}/api/topics`, { headers: withUser() })
  return parseJson<{ topics: SDTopic[] }>(res)
}

export async function startQuiz(topicSlug: string) {
  const res = await fetch(`${base}/api/quiz/start`, {
    method: 'POST',
    headers: withUser({ 'Content-Type': 'application/json' }),
    body: JSON.stringify({ topic_slug: topicSlug }),
  })
  return parseJson<{
    session_id: string
    topic_slug: string
    topic_title: string
    questions: SDQuestion[]
  }>(res)
}

export async function submitAnswer(
  sessionId: string,
  questionIndex: number,
  selectedIndex: number,
) {
  const res = await fetch(`${base}/api/quiz/answer`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      session_id: sessionId,
      question_index: questionIndex,
      selected_index: selectedIndex,
    }),
  })
  return parseJson<{ correct: boolean; correct_index: number; explanation: string }>(res)
}

export async function completeQuiz(sessionId: string, score: number, total: number) {
  const res = await fetch(`${base}/api/quiz/complete`, {
    method: 'POST',
    headers: withUser({ 'Content-Type': 'application/json' }),
    body: JSON.stringify({ session_id: sessionId, score, total }),
  })
  return parseJson<{ ok: boolean }>(res)
}
