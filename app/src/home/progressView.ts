import { challengeSets } from "../challenge/challenge";
import { allLessons, type Manifest } from "../content/manifest";
import type { Level, ProgressMap } from "../engine/types";
import { isLessonUnlocked } from "../engine/unlock";
import type { SaveState } from "../store/schema";

export type LessonState = { kind: "locked" } | { kind: "new" } | { kind: "learning"; level: Level } | { kind: "mastered" };

export function lessonState(lessonId: string, m: Manifest, progress: ProgressMap): LessonState {
  const p = progress[lessonId];
  if (p?.mastered) return { kind: "mastered" };
  if (!isLessonUnlocked(lessonId, m, progress)) return { kind: "locked" };
  if (!p || (p.level === 1 && p.recent.length === 0)) return { kind: "new" };
  return { kind: "learning", level: p.level };
}

/** `title` is the short name ("Bài 4", "Chủ đề 1"); `detail` the textbook title. */
export interface BadgeItem { id: string; title: string; detail: string; big: boolean; earned: boolean; topic: number }

/** Every badge in topic order: the topic's big badge, then one per lesson. */
export function badgeShelf(m: Manifest, earned: string[]): BadgeItem[] {
  const has = new Set(earned);
  return m.topics.flatMap((t) => [
    { id: `badge-${t.id}`, title: `Chủ đề ${t.number}`, detail: t.title, big: true, earned: has.has(`badge-${t.id}`), topic: t.number },
    ...t.lessons.map((l) => ({ id: `badge-${l.id}`, title: `Bài ${l.number}`, detail: l.title, big: false, earned: has.has(`badge-${l.id}`), topic: t.number })),
  ]).concat(challengeSets(m).map((c, i) => (
    { id: c.badge, title: c.title, detail: "Đạt 8 điểm trở lên", big: true, earned: has.has(c.badge), topic: m.topics.length + 1 + i })));
}

export interface CreatureItem { id: string; name: string; color: string; skill: string; found: boolean }

export function creatureShelf(m: Manifest, found: string[]): CreatureItem[] {
  return m.skills.map((s) => ({ ...s.creature, skill: s.name, found: found.includes(s.creature.id) }));
}

/** Toast lines for newly won badges and creatures. */
export function rewardNames(m: Manifest, badges: string[], creatures: string[]): string[] {
  const shelf = new Map(badgeShelf(m, []).map((b) => [b.id, b]));
  const names = badges.map((id) => {
    const b = shelf.get(id);
    if (!b) return `Huy hiệu mới`;
    return b.big ? `Huy hiệu lớn: ${b.title}` : `Huy hiệu mới: ${b.title}`;
  });
  const found = new Map(m.skills.map((s) => [s.creature.id, s.creature.name]));
  return [...names, ...creatures.map((id) => `Bạn mới trên đảo: ${found.get(id) ?? id}`)];
}

export interface MascotLine { text: string; suggestLesson: boolean }

/** What Mây says on the home screen, most useful first. */
export function mascotLine(m: Manifest, save: SaveState): MascotLine {
  if (save.recoveredFromError) {
    return { text: "Mình không đọc được bài đã lưu nên đảo bắt đầu lại. Nhờ bố mẹ khôi phục bản sao lưu nhé.", suggestLesson: false };
  }
  const total = Object.values(save.inventory).reduce((a, b) => a + b, 0);
  if (total === 0) return { text: "Hết khối rồi! Mình học một bài để có thêm khối nhé.", suggestLesson: true };
  const review = allLessons(m).find((l) => save.review.includes(l.id));
  if (review) return { text: `Mình ôn lại Bài ${review.number} một chút nhé.`, suggestLesson: false };
  return { text: "Chào con! Học một bài rồi xây đảo nhé.", suggestLesson: false };
}
