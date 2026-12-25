import { useState } from "react";
import { allLessons, loadPool, type Question } from "../content/manifest";
import { lessonState, type LessonState } from "../home/progressView";
import { useGame, useGameStore } from "../store/GameContext";
import { withReported } from "./actions";

function words(s: LessonState): string {
  if (s.kind === "locked") return "đang khoá";
  if (s.kind === "new") return "chưa học";
  if (s.kind === "mastered") return "đã giỏi";
  return `đang học mức ${s.level}`;
}

/** Pool file for a question id g2m-<lesson>-L<level>-<n>. */
const poolPathOf = (id: string) => {
  const [, lesson, level] = id.split("-");
  return `pools/${lesson}-${level}.json`;
};

function Mistakes({ ids }: { ids: string[] }) {
  const store = useGameStore();
  const reported = useGame((s) => s.save!.reported);
  const [questions, setQuestions] = useState<Question[] | null>(null);
  const [failed, setFailed] = useState(false);
  const load = async () => {
    if (questions) return;
    try {
      const pools = await Promise.all([...new Set(ids.map(poolPathOf))].map((p) => loadPool(p)));
      const all = new Map(pools.flatMap((p) => p.questions).map((q) => [q.id, q]));
      setQuestions(ids.map((id) => all.get(id)).filter((q): q is Question => !!q));
    } catch {
      setFailed(true);
    }
  };
  const report = (id: string) => {
    const save = store.getState().save!;
    void store.getState().commit(withReported(save, id));
  };
  return (
    <details onToggle={(e) => (e.currentTarget as HTMLDetailsElement).open && void load()}>
      <summary>{ids.length} câu sai</summary>
      {failed && <p>Không tải được câu hỏi. Kiểm tra mạng rồi mở lại.</p>}
      {questions?.map((q) => (
        <article key={q.id} className="mistake">
          <p className="mistake-prompt">{q.prompt.text}</p>
          <ol>{q.solution.steps.map((s, i) => <li key={i}>{s}</li>)}</ol>
          {reported.includes(q.id)
            ? <p className="mistake-reported">Đã báo, câu này sẽ không hiện nữa.</p>
            : <button type="button" className="block small" onClick={() => report(q.id)}>Báo câu này sai</button>}
        </article>
      ))}
    </details>
  );
}

/** Every lesson's state and the questions he got wrong, with their worked steps. */
export function ProgressSection() {
  const manifest = useGame((s) => s.manifest)!;
  const save = useGame((s) => s.save)!;
  return (
    <section className="parent-section" aria-label="Tiến độ">
      <h2>Tiến độ</h2>
      <table className="progress-table">
        <tbody>
          {allLessons(manifest).map((l) => {
            const ids = [...new Set(save.mistakes[l.id] ?? [])];
            return (
              <tr key={l.id}>
                <th scope="row">Bài {l.number}</th>
                <td>{l.title}</td>
                <td>{words(lessonState(l.id, manifest, save.progress))}{save.review.includes(l.id) ? " · cần ôn" : ""}</td>
                <td>{ids.length > 0 ? <Mistakes ids={ids} /> : null}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </section>
  );
}
