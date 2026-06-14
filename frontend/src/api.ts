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
  lesson_count: number
  lessons_completed: number
  completed: boolean
}

export interface SDLessonSummary {
  id: number
  slug: string
  title: string
  position_order: number
  question_count: number
  completed: boolean
}

export interface SDChapter {
  topic: {
    slug: string
    title: string
    description: string
    chapter_num: number
    part_num: number
  }
  lessons: SDLessonSummary[]
}

export interface SDChoice {
  id: number
  text: string
}

export interface SDLessonQuestion {
  id: number
  prompt: string
  choices: SDChoice[]
}

export interface SDLesson {
  id: number
  slug: string
  title: string
  content: string
  topic_slug: string
  topic_title: string
  prev_lesson_slug: string | null
  next_lesson_slug: string | null
  completed: boolean
  questions: SDLessonQuestion[]
}

export async function fetchTopics() {
  const res = await fetch(`${base}/api/topics`, { headers: withUser() })
  return parseJson<{ topics: SDTopic[] }>(res)
}

export async function fetchChapter(topicSlug: string) {
  const res = await fetch(`${base}/api/chapters/${encodeURIComponent(topicSlug)}`, {
    headers: withUser(),
  })
  return parseJson<SDChapter>(res)
}

export async function fetchLesson(lessonSlug: string) {
  const res = await fetch(`${base}/api/lessons/${encodeURIComponent(lessonSlug)}`, {
    headers: withUser(),
  })
  return parseJson<SDLesson>(res)
}

export async function submitAnswer(
  lessonSlug: string,
  questionId: number,
  choiceId: number,
) {
  const res = await fetch(`${base}/api/lessons/${encodeURIComponent(lessonSlug)}/answer`, {
    method: 'POST',
    headers: withUser({ 'Content-Type': 'application/json' }),
    body: JSON.stringify({ question_id: questionId, choice_id: choiceId }),
  })
  return parseJson<{ correct: boolean; correct_choice_id: number; explanation: string }>(res)
}

export async function completeLesson(lessonSlug: string) {
  const res = await fetch(`${base}/api/lessons/${encodeURIComponent(lessonSlug)}/complete`, {
    method: 'POST',
    headers: withUser({ 'Content-Type': 'application/json' }),
  })
  return parseJson<{ ok: boolean }>(res)
}
