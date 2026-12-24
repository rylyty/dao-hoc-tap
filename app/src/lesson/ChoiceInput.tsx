interface ChoiceInputProps {
  choices: string[];
  selected: number | null;
  onSelect(index: number): void;
}

/** Multiple choice as a row of blocks; the chosen one stays pressed down. */
export function ChoiceInput({ choices, selected, onSelect }: ChoiceInputProps) {
  return (
    <div className="choices" role="group" aria-label="Chọn đáp án">
      {choices.map((c, i) => (
        <button key={i} type="button" className="block" aria-pressed={selected === i} onClick={() => onSelect(i)}>
          {c}
        </button>
      ))}
    </div>
  );
}
