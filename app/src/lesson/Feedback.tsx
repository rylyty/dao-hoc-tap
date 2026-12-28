import { imageUrl, type Question } from "../content/manifest";
import { Mascot } from "../home/Mascot";
import { useGame } from "../store/GameContext";
import type { AnswerOutcome } from "../store/game";
import { areaOpenedText } from "../world/world";

interface FeedbackProps {
  question: Question;
  correct: boolean;
  outcome: AnswerOutcome;
  imageRoot: string;
  onNext(): void;
}

function blocksWon(outcome: AnswerOutcome): number {
  return Object.values(outcome.reward.blocks).reduce((a, b) => a + b, 0);
}

function headline(correct: boolean): string {
  return correct ? "Đúng rồi!" : "Chưa đúng, cùng xem lại nhé.";
}

function extra(outcome: AnswerOutcome): string | null {
  if (outcome.event === "mastered") return "Con đã giỏi bài này! Có huy hiệu mới.";
  if (outcome.event === "level-up") return "Lên mức mới! Có thêm một ngôi sao.";
  if (outcome.event === "step-back") return "Câu sau mình nhìn hình cho dễ hơn nhé.";
  return null;
}

/** After an answer: praise and blocks won, or the worked steps and picture. Always a new question next. */
export function Feedback({ question, correct, outcome, imageRoot, onNext }: FeedbackProps) {
  const won = blocksWon(outcome);
  const stage = useGame((s) => s.save?.profile.mascotStage ?? 0);
  const world = useGame((s) => s.world);
  const opened = world ? areaOpenedText(world, outcome.reward.landPatches) : null;
  return (
    <div className={`feedback ${correct ? "right" : "look"}`} aria-live="polite">
      <div className="feedback-head">
        <Mascot stage={stage} size={64} mood={correct ? "happy" : "kind"} />
        <p className="feedback-title">{headline(correct)}</p>
      </div>
      {extra(outcome) && <p className="feedback-extra">{extra(outcome)}</p>}
      {opened && <p className="feedback-extra">{opened}</p>}
      {won > 0 && <p className="feedback-blocks">+{won} khối</p>}
      {!correct && (
        <section className="review" aria-label="Cùng xem lại">
          <ol>
            {question.solution.steps.map((s, i) => <li key={i}>{s}</li>)}
          </ol>
          {question.solution.images.map((img) => (
            <img key={img.src} src={imageUrl(imageRoot + img.src)} alt={img.alt} width={img.width} height={img.height} />
          ))}
        </section>
      )}
      <button type="button" className="block go next" onClick={onNext} autoFocus>Câu tiếp theo</button>
    </div>
  );
}
