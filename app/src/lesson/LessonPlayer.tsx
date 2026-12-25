import { useCallback, useEffect, useRef, useState } from "react";
import { allLessons, imageUrl, loadPool, type Pool, type Question } from "../content/manifest";
import type { WarmupRef } from "../engine/picker";
import { pickQuestion } from "../engine/picker";
import { ROUND_SIZE } from "../engine/tuning";
import { useGame, useGameStore } from "../store/GameContext";
import type { AnswerOutcome } from "../store/game";
import { blankKinds, checkAnswer, isComplete, type Response } from "./answer";
import { ChoiceInput } from "./ChoiceInput";
import { Feedback } from "./Feedback";
import { NumberPad } from "./NumberPad";
import { Prompt } from "./Prompt";
import { questionPictures } from "./pictures";
import { afterAnswer, newSession, nextRound, nextTarget, type SessionState, type Target } from "./session";
import { SignButtons } from "./SignButtons";
import { speak } from "./speech";
import "./lesson.css";

export type ExitReason = "home" | "build" | "time-up";

interface LessonPlayerProps {
  lessonId: string;
  warmups: WarmupRef[];
  onExit(reason: ExitReason): void;
  fetchPool?: (path: string) => Promise<Pool>;
  rng?: () => number;
  /** Today's time is used up: the question on screen is finished, then the player leaves instead of going on. */
  timeUp?: boolean;
}

interface Current { target: Target; question: Question; imageRoot: string }
type Phase =
  | { name: "loading" }
  | { name: "question" }
  | { name: "feedback"; correct: boolean; outcome: AnswerOutcome }
  | { name: "round-end" }
  | { name: "empty" }
  | { name: "error"; message: string };


const emptyResponse = (q: Question): Response => (q.type === "gapfill" ? (q.answer as string[]).map(() => "") : null);

export function LessonPlayer({ lessonId, warmups, onExit, fetchPool = loadPool, rng = Math.random, timeUp = false }: LessonPlayerProps) {
  const store = useGameStore();
  const manifest = useGame((s) => s.manifest)!;
  const readAloud = useGame((s) => s.save?.settings.readAloud ?? true);
  const lesson = allLessons(manifest).find((l) => l.id === lessonId);
  const pools = useRef(new Map<string, Pool>());
  const [session, setSession] = useState<SessionState>(() => newSession(warmups));
  const [results, setResults] = useState<boolean[]>([]);
  const [current, setCurrent] = useState<Current | null>(null);
  const [phase, setPhase] = useState<Phase>({ name: "loading" });
  const [response, setResponse] = useState<Response>(null);
  const [active, setActive] = useState(0);
  const checking = useRef(false);

  const loadNext = useCallback(async (s: SessionState) => {
    const save = store.getState().save!;
    const target = nextTarget(s, lessonId, save.progress);
    if (!target) return setPhase({ name: "round-end" });
    const entry = allLessons(manifest).find((l) => l.id === target.lesson);
    const path = entry?.pools[String(target.level) as "1" | "2" | "3"];
    if (!path) return setPhase({ name: "empty" });
    try {
      let pool = pools.current.get(path);
      if (!pool) {
        pool = await fetchPool(path);
        pools.current.set(path, pool);
      }
      const question = pickQuestion(pool.questions, save.seen, new Set(save.reported), rng);
      if (!question) return setPhase({ name: "empty" });
      setCurrent({ target, question, imageRoot: pool.image_root });
      setResponse(emptyResponse(question));
      setActive(0);
      checking.current = false; // a new question on screen: "Kiểm tra" works again
      setPhase({ name: "question" });
    } catch {
      setPhase({ name: "error", message: "Không tải được câu hỏi. Kiểm tra mạng rồi thử lại." });
    }
  }, [store, lessonId, manifest, fetchPool, rng]);

  useEffect(() => { void loadNext(session); }, []); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (phase.name === "question" && current && readAloud) speak(current.question.prompt.text);
  }, [phase.name, current, readAloud]);

  if (!lesson) return <p className="screen-message">Không tìm thấy bài học này.</p>;

  const check = async () => {
    // a second tap while the answer is being saved must not record it again
    if (!current || checking.current || !isComplete(current.question, response)) return;
    checking.current = true;
    const correct = checkAnswer(current.question, response);
    const { target, question } = current;
    const outcome = await store.getState().answer({
      lessonId: target.lesson, questionId: question.id, correct, hint: target.hint, warmup: target.warmup,
    }).catch((e: unknown) => { checking.current = false; throw e; });
    if (!target.warmup) setResults((r) => [...r, correct]);
    setSession((s) => afterAnswer(s, target.warmup));
    setPhase({ name: "feedback", correct, outcome });
  };

  const goNext = () => {
    if (timeUp) return onExit("time-up");
    setPhase({ name: "loading" });
    void loadNext(session);
  };
  const again = () => {
    if (timeUp) return onExit("time-up");
    const s = nextRound(session);
    setSession(s);
    setResults([]);
    setPhase({ name: "loading" });
    void loadNext(s);
  };

  const setBlank = (i: number, v: string) =>
    setResponse((r) => (r as string[]).map((x, j) => (j === i ? v : x)));
  const kinds = current?.question.type === "gapfill" ? blankKinds(current.question) : [];
  const typeDigit = (d: string) => {
    if (kinds[active] !== "digits") return;
    const value = ((response as string[])[active] ?? "") + d;
    setBlank(active, value.slice(0, 3));
  };
  const erase = () => kinds[active] === "digits" && setBlank(active, ((response as string[])[active] ?? "").slice(0, -1));
  const putSign = (sign: string) => {
    const values = response as string[];
    const target = kinds[active] === "sign" ? active : kinds.findIndex((k, i) => k === "sign" && !values[i]);
    if (target >= 0) setBlank(target, sign);
  };

  return (
    <main className="lesson">
      <header className="lesson-bar">
        <button type="button" className="block home" onClick={() => onExit("home")} aria-label="Về nhà">⌂</button>
        <div className="lesson-title">
          <span>{lesson.title}</span>
          {current?.target.warmup && phase.name !== "round-end" && <span className="tag">Khởi động</span>}
        </div>
        <ol className="round-slots" aria-label={`Đã làm ${results.length} trên ${ROUND_SIZE} câu`}>
          {Array.from({ length: ROUND_SIZE }, (_, i) => (
            <li key={i} className={results[i] === undefined ? "" : results[i] ? "won" : "tried"} />
          ))}
        </ol>
      </header>

      {phase.name === "loading" && <p className="screen-message">Đang chuẩn bị câu hỏi…</p>}
      {phase.name === "error" && (
        <div className="screen-message">
          <p>{phase.message}</p>
          <button type="button" className="block go" onClick={goNext}>Thử lại</button>
        </div>
      )}
      {phase.name === "empty" && (
        <div className="screen-message">
          <p>Bài này đang được sửa câu hỏi. Con chọn bài khác nhé.</p>
          <button type="button" className="block" onClick={() => onExit("home")}>Về nhà</button>
        </div>
      )}
      {phase.name === "round-end" && (
        <section className="round-end">
          <h1>Xong một lượt!</h1>
          <p>Con đúng {results.filter(Boolean).length} trên {ROUND_SIZE} câu.</p>
          <div className="round-actions">
            <button type="button" className="block go" onClick={again}>Học tiếp</button>
            <button type="button" className="block wood" onClick={() => onExit("build")}>Đi xây đảo</button>
          </div>
        </section>
      )}

      {current && (phase.name === "question" || phase.name === "feedback") && (
        <article
          className="question"
          data-testid="question"
          data-question-id={current.question.id}
          data-level={current.target.level}
          data-warmup={String(current.target.warmup)}
        >
          <div className="question-head">
            <button type="button" className="block speaker" aria-label="Đọc to" onClick={() => speak(current.question.prompt.text)}>🔊</button>
            {current.target.hint && <span className="tag hint">Gợi ý: nhìn hình</span>}
          </div>
          <Prompt
            question={current.question}
            values={Array.isArray(response) ? (response as string[]) : []}
            active={active}
            onFocus={setActive}
            onChange={setBlank}
          />
          {questionPictures(current.question).map((img) => (
            <img key={img.src} className="prompt-image" src={imageUrl(current.imageRoot + img.src)} alt={img.alt}
                 width={img.width} height={img.height} />
          ))}

          {phase.name === "question" && (
            <div className="answer-area">
              {current.question.type !== "gapfill" && (
                <ChoiceInput choices={current.question.choices ?? []} selected={typeof response === "number" ? response : null}
                             onSelect={(i) => setResponse(i)} />
              )}
              {kinds.includes("sign") && <SignButtons onSign={putSign} />}
              {kinds.includes("digits") && <NumberPad onDigit={typeDigit} onErase={erase} />}
              <button type="button" className="block go check" disabled={!isComplete(current.question, response)} onClick={check}>
                Kiểm tra
              </button>
            </div>
          )}
          {phase.name === "feedback" && (
            <Feedback question={current.question} correct={phase.correct} outcome={phase.outcome}
                      imageRoot={current.imageRoot} onNext={goNext} />
          )}
        </article>
      )}
    </main>
  );
}
