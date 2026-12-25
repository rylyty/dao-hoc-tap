import { useEffect, useRef, useState } from "react";
import { imageUrl } from "../content/manifest";
import { Mascot } from "../home/Mascot";
import { blankKinds, type Response } from "../lesson/answer";
import { ChoiceInput } from "../lesson/ChoiceInput";
import { NumberPad } from "../lesson/NumberPad";
import { Prompt } from "../lesson/Prompt";
import { SignButtons } from "../lesson/SignButtons";
import { speak } from "../lesson/speech";
import { useGame, useGameStore } from "../store/GameContext";
import {
  CHALLENGE_PASS, challengeSets, formatElapsed, formatPoints, loadPaper, nextPaper, paperQuestions, questionPoints,
  isUntouched, recordChallenge, scorePaper, unanswered, type Paper, type PaperQuestion,
} from "./challenge";
import "../lesson/lesson.css";
import "./challenge.css";

type Phase =
  | { name: "loading" } | { name: "error"; message: string } | { name: "intro" }
  | { name: "paper"; index: number; confirm?: number } | { name: "result"; score: number; earned: boolean; seconds: number };

const SECOND_MS = 1000;
const MAX_DIGITS = 3;

const emptyResponse = (q: PaperQuestion): Response => (q.type === "gapfill" ? (q.answer as string[]).map(() => "") : null);

function useElapsed(running: boolean): number {
  const [seconds, setSeconds] = useState(0);
  useEffect(() => {
    if (!running) return;
    const id = window.setInterval(() => setSeconds((s) => s + 1), SECOND_MS);
    return () => window.clearInterval(id);
  }, [running]);
  return seconds;
}

/** One answer area: choices, or the blanks with a keypad and sign buttons. */
function QuestionCard({ q, imageRoot, response, onChange }: {
  q: PaperQuestion; imageRoot: string; response: Response; onChange(r: Response): void;
}) {
  const [active, setActive] = useState(0);
  const kinds = q.type === "gapfill" ? blankKinds(q) : [];
  const values = Array.isArray(response) ? (response as string[]) : [];
  const setBlank = (i: number, v: string) => onChange(values.map((x, j) => (j === i ? v : x)));
  const typeDigit = (d: string) => kinds[active] === "digits" && setBlank(active, (values[active] + d).slice(0, MAX_DIGITS));
  const erase = () => kinds[active] === "digits" && setBlank(active, values[active].slice(0, -1));
  const putSign = (sign: string) => {
    const target = kinds[active] === "sign" ? active : kinds.findIndex((k, i) => k === "sign" && !values[i]);
    if (target >= 0) setBlank(target, sign);
  };
  return (
    <article className="question" data-testid="paper-question" data-question-id={q.id}>
      <div className="question-head">
        <button type="button" className="block speaker" aria-label="Đọc to" onClick={() => speak(q.prompt.text)}>🔊</button>
        <span className="tag">{formatPoints(q.points)} điểm</span>
      </div>
      <Prompt question={q} values={values} active={active} onFocus={setActive} onChange={setBlank} />
      {q.prompt.images.map((img) => (
        <img key={img.src} className="prompt-image" src={imageUrl(imageRoot + img.src)} alt={img.alt} width={img.width} height={img.height} />
      ))}
      <div className="answer-area">
        {q.type !== "gapfill" && (
          <ChoiceInput choices={q.choices ?? []} selected={typeof response === "number" ? response : null} onSelect={(i) => onChange(i)} />
        )}
        {kinds.includes("sign") && <SignButtons onSign={putSign} />}
        {kinds.includes("digits") && <NumberPad onDigit={typeDigit} onErase={erase} />}
      </div>
    </article>
  );
}

function Review({ paper, responses }: { paper: Paper; responses: Response[] }) {
  return (
    <ol className="paper-review" aria-label="Xem lại bài làm">
      {paperQuestions(paper).map((q, i) => {
        const got = questionPoints(q, responses[i]);
        return (
          <li key={q.id} className={got === q.points ? "full" : "missed"}>
            <p><strong>Câu {i + 1}</strong>: {formatPoints(got)} / {formatPoints(q.points)} điểm</p>
            {got < q.points && (
              <details>
                <summary>Xem lời giải</summary>
                <p>{q.prompt.text}</p>
                <ol>{q.solution.steps.map((s, k) => <li key={k}>{s}</li>)}</ol>
              </details>
            )}
          </li>
        );
      })}
    </ol>
  );
}

/** A paper of one challenge set (mid-term, end of semester): no time limit, elapsed time shown, scored out of 10. */
export function BigChallenge({ setId, onExit }: { setId: string; onExit(): void }) {
  const store = useGameStore();
  const manifest = useGame((s) => s.manifest)!;
  const stage = useGame((s) => s.save!.profile.mascotStage);
  const set = challengeSets(manifest).find((c) => c.id === setId);
  const [ref] = useState(() => (set ? nextPaper(manifest, store.getState().save!.challenges, set) : undefined));
  const [paper, setPaper] = useState<Paper | null>(null);
  const [responses, setResponses] = useState<Response[]>([]);
  const [phase, setPhase] = useState<Phase>({ name: "loading" });
  const seconds = useElapsed(phase.name === "paper");
  const loaded = useRef(false);
  const submitting = useRef(false);

  useEffect(() => {
    if (loaded.current || !ref) return;
    loaded.current = true;
    loadPaper(ref.path)
      .then((p) => { setPaper(p); setResponses(paperQuestions(p).map(emptyResponse)); setPhase({ name: "intro" }); })
      .catch((e: unknown) => setPhase({ name: "error", message: e instanceof Error ? e.message : "Không tải được đề thi." }));
  }, [ref]);

  if (!ref || !set) return <p className="screen-message">Chưa có đề thử thách.</p>;
  const questions = paper ? paperQuestions(paper) : [];

  const submit = async () => {
    if (!paper || submitting.current) return;
    submitting.current = true;
    const score = scorePaper(paper, responses);
    const outcome = recordChallenge(store.getState().save!, manifest, set, paper.id, score);
    await store.getState().commit(outcome.save);
    setPhase({ name: "result", score, earned: outcome.earned, seconds });
  };

  return (
    <main className="lesson challenge" data-paper-id={ref.id}>
      <header className="lesson-bar">
        <button type="button" className="block home" onClick={onExit} aria-label="Về nhà">⌂</button>
        <div className="lesson-title"><span>{set.title}</span></div>
        {phase.name === "paper" && (
          <span className="elapsed" aria-label={`Đã làm ${formatElapsed(seconds)}`}>⏱ {formatElapsed(seconds)}</span>
        )}
      </header>

      {phase.name === "loading" && <p className="screen-message">Đang chuẩn bị đề…</p>}
      {phase.name === "error" && <p className="screen-message">{phase.message}</p>}

      {phase.name === "intro" && paper && (
        <section className="round-end challenge-intro">
          <Mascot stage={stage} size={120} />
          <h1>{paper.title}</h1>
          <p>{questions.length} câu, 10 điểm. Không giới hạn thời gian, con cứ làm thong thả.</p>
          <p>Đạt từ {CHALLENGE_PASS} điểm để nhận huy hiệu {set.title} và một khối Vàng.</p>
          <button type="button" className="block go" onClick={() => setPhase({ name: "paper", index: 0 })}>Bắt đầu</button>
        </section>
      )}

      {phase.name === "paper" && paper && (
        <>
          <ol className="paper-dots" aria-label={`Câu ${phase.index + 1} trên ${questions.length}`}>
            {questions.map((q, i) => (
              <li key={q.id}>
                <button type="button" aria-label={`Câu ${i + 1}`} aria-current={i === phase.index ? "step" : undefined}
                        onClick={() => setPhase({ name: "paper", index: i })}>{i + 1}</button>
              </li>
            ))}
          </ol>
          <QuestionCard key={questions[phase.index].id} q={questions[phase.index]} imageRoot={paper.image_root}
                        response={responses[phase.index]}
                        onChange={(r) => setResponses((all) => all.map((x, i) => (i === phase.index ? r : x)))} />
          <nav className="paper-nav">
            <button type="button" className="block" disabled={phase.index === 0}
                    onClick={() => setPhase({ name: "paper", index: phase.index - 1 })}>Câu trước</button>
            {phase.index < questions.length - 1
              ? <button type="button" className="block go" onClick={() => setPhase({ name: "paper", index: phase.index + 1 })}>Câu tiếp</button>
              : <button type="button" className="block warm" onClick={() => {
                  const left = unanswered(paper, responses);
                  if (left > 0 && phase.confirm === undefined) return setPhase({ ...phase, confirm: left });
                  void submit();
                }}>Nộp bài</button>}
          </nav>
          {phase.confirm !== undefined && (
            <div className="paper-confirm" role="alertdialog" aria-label="Còn câu chưa làm">
              <p>Còn {phase.confirm} câu chưa làm. Con muốn làm tiếp hay nộp bài luôn?</p>
              <div className="round-actions">
                <button type="button" className="block go"
                        onClick={() => setPhase({ name: "paper", index: Math.max(0, responses.findIndex(isUntouched)) })}>Làm tiếp</button>
                <button type="button" className="block warm" onClick={() => void submit()}>Nộp bài luôn</button>
              </div>
            </div>
          )}
        </>
      )}

      {phase.name === "result" && paper && (
        <section className="round-end challenge-result">
          <Mascot stage={stage} size={120} mood={phase.score >= CHALLENGE_PASS ? "happy" : "kind"} />
          <h1>{formatPoints(phase.score)} điểm</h1>
          <p>
            {phase.earned ? `Giỏi quá! Con nhận huy hiệu ${set.title} và 1 khối Vàng.`
              : phase.score >= CHALLENGE_PASS ? "Giỏi quá! Con lại đạt từ 8 điểm."
              : `Con cần ${CHALLENGE_PASS} điểm để nhận huy hiệu. Ôn thêm rồi thử lại nhé!`}
          </p>
          <p>Thời gian làm bài: {formatElapsed(phase.seconds)}</p>
          <Review paper={paper} responses={responses} />
          <div className="round-actions">
            <button type="button" className="block go" onClick={onExit}>Về nhà</button>
          </div>
        </section>
      )}
    </main>
  );
}
