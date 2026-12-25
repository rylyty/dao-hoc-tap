import { isChallengeUnlocked } from "../challenge/challenge";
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
  onChallenge(): void;
}

export function TopicMap({ onPlay, onHome, onChallenge }: TopicMapProps) {
  const manifest = useGame((s) => s.manifest)!;
  const progress = useGame((s) => s.save!.progress);
  const challengeOpen = isChallengeUnlocked(manifest, progress);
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
      {manifest.papers.length > 0 && (
        <section className="challenge-gate" aria-label="Thử thách lớn">
          <button type="button" className="block warm" disabled={!challengeOpen} onClick={onChallenge}>Thử thách lớn</button>
          <p>{challengeOpen ? "Làm một đề kiểm tra giữa kì, không giới hạn thời gian." : "Giỏi hết Chủ đề 1, 2, 3 để mở."}</p>
        </section>
      )}
    </PageFrame>
  );
}
