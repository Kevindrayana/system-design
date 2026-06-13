"""System design learning service (DDIA roadmap).

Boot.dev-style structure: chapters (topics) contain ordered lessons; each lesson
teaches a concept then checks it with a few questions. Progress is tracked per
lesson; a chapter is complete when all its lessons are complete.
"""

from __future__ import annotations

import random
from typing import Any

from models import connect


def get_topics_with_progress(user_id: str) -> list[dict[str, Any]]:
    conn = connect()
    rows = conn.execute(
        """
        SELECT t.id, t.slug, t.title, t.description, t.chapter_num,
               t.part_num, t.position_order, t.prerequisites,
               (SELECT COUNT(*) FROM sd_lessons l WHERE l.topic_id = t.id) AS lesson_count,
               (SELECT COUNT(*)
                  FROM sd_lesson_progress lp
                  JOIN sd_lessons l ON l.id = lp.lesson_id
                 WHERE l.topic_id = t.id AND lp.user_id = ? AND lp.completed = 1
               ) AS lessons_completed
        FROM sd_topics t
        ORDER BY t.part_num, t.position_order
        """,
        (user_id,),
    ).fetchall()
    conn.close()

    result = []
    for r in rows:
        d = dict(r)
        d["completed"] = d["lesson_count"] > 0 and d["lessons_completed"] >= d["lesson_count"]
        result.append(d)
    return result


def get_topic_by_slug(slug: str) -> dict[str, Any] | None:
    conn = connect()
    row = conn.execute("SELECT * FROM sd_topics WHERE slug = ?", (slug,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_chapter(topic_slug: str, user_id: str) -> tuple[dict[str, Any] | None, str | None]:
    topic = get_topic_by_slug(topic_slug)
    if not topic:
        return None, "Topic not found"

    conn = connect()
    rows = conn.execute(
        """
        SELECT l.id, l.slug, l.title, l.position_order,
               (SELECT COUNT(*) FROM sd_questions q WHERE q.lesson_id = l.id) AS question_count,
               COALESCE(lp.completed, 0) AS completed
        FROM sd_lessons l
        LEFT JOIN sd_lesson_progress lp ON lp.lesson_id = l.id AND lp.user_id = ?
        WHERE l.topic_id = ?
        ORDER BY l.position_order
        """,
        (user_id, topic["id"]),
    ).fetchall()
    conn.close()

    lessons = []
    for r in rows:
        d = dict(r)
        d["completed"] = bool(d["completed"])
        lessons.append(d)

    return {
        "topic": {
            "slug": topic["slug"],
            "title": topic["title"],
            "description": topic["description"],
            "chapter_num": topic["chapter_num"],
            "part_num": topic["part_num"],
        },
        "lessons": lessons,
    }, None


def get_lesson(lesson_slug: str, user_id: str) -> tuple[dict[str, Any] | None, str | None]:
    conn = connect()
    lesson = conn.execute(
        "SELECT * FROM sd_lessons WHERE slug = ?", (lesson_slug,)
    ).fetchone()
    if not lesson:
        conn.close()
        return None, "Lesson not found"
    lesson = dict(lesson)

    topic = conn.execute(
        "SELECT slug, title FROM sd_topics WHERE id = ?", (lesson["topic_id"],)
    ).fetchone()

    # Linear neighbours within the same chapter, by position_order.
    prev_row = conn.execute(
        """
        SELECT slug FROM sd_lessons
        WHERE topic_id = ? AND position_order < ?
        ORDER BY position_order DESC LIMIT 1
        """,
        (lesson["topic_id"], lesson["position_order"]),
    ).fetchone()
    next_row = conn.execute(
        """
        SELECT slug FROM sd_lessons
        WHERE topic_id = ? AND position_order > ?
        ORDER BY position_order ASC LIMIT 1
        """,
        (lesson["topic_id"], lesson["position_order"]),
    ).fetchone()

    q_rows = conn.execute(
        "SELECT id, prompt FROM sd_questions WHERE lesson_id = ? ORDER BY position_order, id",
        (lesson["id"],),
    ).fetchall()

    questions = []
    for q in q_rows:
        choices = conn.execute(
            "SELECT id, text FROM sd_choices WHERE question_id = ? ORDER BY id",
            (q["id"],),
        ).fetchall()
        # Shuffle so the correct answer isn't always in the same position.
        # Order is irrelevant to grading, which is keyed on choice id.
        shuffled = [{"id": c["id"], "text": c["text"]} for c in choices]
        random.shuffle(shuffled)
        # Note: is_correct is deliberately NOT sent to the client.
        questions.append(
            {
                "id": q["id"],
                "prompt": q["prompt"],
                "choices": shuffled,
            }
        )

    progress = conn.execute(
        "SELECT completed FROM sd_lesson_progress WHERE lesson_id = ? AND user_id = ?",
        (lesson["id"], user_id),
    ).fetchone()
    conn.close()

    return {
        "id": lesson["id"],
        "slug": lesson["slug"],
        "title": lesson["title"],
        "content": lesson["content"],
        "topic_slug": topic["slug"] if topic else "",
        "topic_title": topic["title"] if topic else "",
        "prev_lesson_slug": prev_row["slug"] if prev_row else None,
        "next_lesson_slug": next_row["slug"] if next_row else None,
        "completed": bool(progress["completed"]) if progress else False,
        "questions": questions,
    }, None


def check_answer(question_id: int, choice_id: int) -> tuple[bool, int | None, str | None, str | None]:
    """Returns (correct, correct_choice_id, explanation, error)."""
    conn = connect()
    question = conn.execute(
        "SELECT id, explanation FROM sd_questions WHERE id = ?", (question_id,)
    ).fetchone()
    if not question:
        conn.close()
        return False, None, None, "question_not_found"

    correct_row = conn.execute(
        "SELECT id FROM sd_choices WHERE question_id = ? AND is_correct = 1",
        (question_id,),
    ).fetchone()
    chosen = conn.execute(
        "SELECT is_correct FROM sd_choices WHERE id = ? AND question_id = ?",
        (choice_id, question_id),
    ).fetchone()
    conn.close()

    if chosen is None:
        return False, None, None, "bad_choice"

    correct_choice_id = correct_row["id"] if correct_row else None
    is_correct = bool(chosen["is_correct"])
    return is_correct, correct_choice_id, question["explanation"], None


def complete_lesson(lesson_slug: str, user_id: str) -> tuple[bool, str | None]:
    conn = connect()
    lesson = conn.execute(
        "SELECT id, topic_id FROM sd_lessons WHERE slug = ?", (lesson_slug,)
    ).fetchone()
    if not lesson:
        conn.close()
        return False, "Lesson not found"

    conn.execute(
        """
        INSERT INTO sd_lesson_progress (user_id, lesson_id, completed, completed_at)
        VALUES (?, ?, 1, datetime('now'))
        ON CONFLICT(user_id, lesson_id) DO UPDATE SET
            completed = 1,
            completed_at = datetime('now')
        """,
        (user_id, lesson["id"]),
    )
    conn.commit()

    # Recompute the parent chapter's completion from its lessons.
    topic_id = lesson["topic_id"]
    counts = conn.execute(
        """
        SELECT
            (SELECT COUNT(*) FROM sd_lessons WHERE topic_id = ?) AS lesson_count,
            (SELECT COUNT(*)
               FROM sd_lesson_progress lp
               JOIN sd_lessons l ON l.id = lp.lesson_id
              WHERE l.topic_id = ? AND lp.user_id = ? AND lp.completed = 1
            ) AS lessons_completed
        """,
        (topic_id, topic_id, user_id),
    ).fetchone()
    completed = 1 if counts["lesson_count"] > 0 and counts["lessons_completed"] >= counts["lesson_count"] else 0

    conn.execute(
        """
        INSERT INTO sd_progress (user_id, topic_id, score, total, completed, last_attempted)
        VALUES (?, ?, ?, ?, ?, datetime('now'))
        ON CONFLICT(user_id, topic_id) DO UPDATE SET
            score = excluded.score,
            total = excluded.total,
            completed = excluded.completed,
            last_attempted = datetime('now')
        """,
        (user_id, topic_id, counts["lessons_completed"], counts["lesson_count"], completed),
    )
    conn.commit()
    conn.close()
    return True, None
