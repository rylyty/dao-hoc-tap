const SIGNS = [">", "<", "="] as const;

/** The three comparison signs as big blocks. */
export function SignButtons({ onSign }: { onSign(sign: string): void }) {
  return (
    <div className="sign-buttons" role="group" aria-label="Chọn dấu">
      {SIGNS.map((s) => (
        <button key={s} type="button" className="block" aria-label={`Dấu ${s}`} onClick={() => onSign(s)}>{s}</button>
      ))}
    </div>
  );
}
