const KEYS = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"];

interface NumberPadProps {
  onDigit(d: string): void;
  onErase(): void;
}

/** On-screen digits so the iPad keyboard never covers the question. */
export function NumberPad({ onDigit, onErase }: NumberPadProps) {
  return (
    <div className="number-pad" role="group" aria-label="Bàn phím số">
      {KEYS.map((k) => (
        <button key={k} type="button" className="block" onClick={() => onDigit(k)}>{k}</button>
      ))}
      <button type="button" className="block erase" aria-label="Xoá" onClick={onErase}>⌫</button>
    </div>
  );
}
