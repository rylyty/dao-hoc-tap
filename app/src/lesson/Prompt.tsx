import type { Question } from "../content/manifest";
import { blankKinds, digitsOnly, splitBlanks } from "./answer";

interface PromptProps {
  question: Question;
  values: string[];
  active: number;
  onFocus(index: number): void;
  onChange(index: number, value: string): void;
}

/** Prompt text with each [ ] drawn as a blank he fills: digits by keypad, signs by sign buttons. */
export function Prompt({ question, values, active, onFocus, onChange }: PromptProps) {
  if (question.type !== "gapfill") return <p className="prompt-text">{question.prompt.text}</p>;
  const kinds = blankKinds(question);
  let n = -1;
  return (
    <p className="prompt-text">
      {splitBlanks(question.prompt.text).map((part, i) => {
        if (part !== null) return <span key={i}>{part}</span>;
        n += 1;
        const index = n;
        const label = `Chỗ trống ${index + 1}`;
        const cls = `blank${index === active ? " active" : ""}`;
        if (kinds[index] === "sign") {
          return (
            <button key={i} type="button" className={`${cls} sign`} aria-label={label} onClick={() => onFocus(index)}>
              {values[index] || "?"}
            </button>
          );
        }
        return (
          <input
            key={i}
            className={cls}
            aria-label={label}
            inputMode="none"
            autoComplete="off"
            value={values[index] ?? ""}
            size={Math.max(2, (values[index] ?? "").length)}
            onFocus={() => onFocus(index)}
            onChange={(e) => onChange(index, digitsOnly(e.target.value))}
          />
        );
      })}
    </p>
  );
}
