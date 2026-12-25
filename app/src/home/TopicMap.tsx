import { challengeSets, isChallengeUnlocked } from "../challenge/challenge";
import "../challenge/challenge.css";
import { useGame } from "../store/GameContext";
import { PageFrame } from "./PageFrame";
import { lessonState, type LessonState } from "./progressView";

function stateWords(s: LessonState): string {
  if (s.kind === "locked") return "đang khoá";
  if (s.kind === "new") return "chưa học";
  if (s.kind === "mastered") return "đã giỏi";
  return `đang học mức ${s.level}`;
}

function mark(s: LessonState): string {
  if (s.kind === "locked") return "🔒";
  if (s.kind === "mastered") return "★";
  if (s.kind === "learning") return "●".repeat(s.level) + "○".repeat(3 - s.level);
  return "";
}

/** The textbook as a path of stepping stones, topic by topic. */
interface TopicMapProps {
  onPlay(lessonId: string): void;
  onHome(): void;
  onChallenge(setId: string): void;
}

/** "Chủ đề 1, 2, 3" for a few topics, "Chủ đề 1 đến 7" for more. */
export function gateWords(n: number): string {
  return n <= 3 ? `Chủ đề ${Array.from({ length: n }, (_, i) => i + 1).join(", ")}` : `Chủ đề 1 đến ${n}`;
}

export function TopicMap({ onPlay, onHome, onChallenge }: TopicMapProps) {
  const manifest = useGame((s) => s.manifest)!;
  const progress = useGame((s) => s.save!.progress);
  return (
    <PageFrame title="Bản đồ bài học" onHome={onHome}>
      {manifest.topics.map((t) => (
        <section key={t.id} className="map-topic" aria-label={`Chủ đề ${t.number}`}>
          <h2>Chủ đề {t.number}: {t.title}</h2>
          <ol className="map-path">
            {t.lessons.map((l) => {
              const st = lessonState(l.id, manifest, progress);
              return (
                <li key={l.id}>
                  <button type="button" className={`block stone ${st.kind}`} disabled={st.kind === "locked"}
                          aria-label={`Bài ${l.number}: ${l.title} — ${stateWords(st)}`} onClick={() => onPlay(l.id)}>
                    <span className="stone-number">{l.number}</span>
                    <span className="stone-mark" aria-hidden="true">{mark(st)}</span>
                  </button>
                  <span className="stone-title" aria-hidden="true">{l.title}</span>
                </li>
              );
            })}
          </ol>
        </section>
      ))}
      {challengeSets(manifest).map((c) => {
        const open = isChallengeUnlocked(manifest, progress, c);
        return (
          <section key={c.id} className="challenge-gate" aria-label={c.title}>
            <button type="button" className="block warm" disabled={!open} onClick={() => onChallenge(c.id)}>{c.title}</button>
            <p>{open ? "Làm một đề kiểm tra 10 điểm, không giới hạn thời gian." : `Giỏi hết ${gateWords(c.gate_topics)} để mở.`}</p>
          </section>
        );
      })}
    </PageFrame>
  );
}
