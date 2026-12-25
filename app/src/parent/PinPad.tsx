import { useState } from "react";

const DIGITS = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"];
const PIN_LENGTH = 4;

/** Four dots and a digit pad; calls onComplete with the 4 digits, then clears. */
export function PinPad({ onComplete }: { onComplete(pin: string): void }) {
  const [pin, setPin] = useState("");
  const press = (d: string) => {
    const next = pin + d;
    if (next.length < PIN_LENGTH) return setPin(next);
    setPin("");
    onComplete(next);
  };
  return (
    <div className="pin">
      <div className="pin-dots" aria-label={`Đã nhập ${pin.length} trên ${PIN_LENGTH} số`}>
        {Array.from({ length: PIN_LENGTH }, (_, i) => <span key={i} className={i < pin.length ? "on" : ""} />)}
      </div>
      <div className="pin-keys" role="group" aria-label="Nhập mã PIN">
        {DIGITS.map((d) => <button key={d} type="button" className="block" onClick={() => press(d)}>{d}</button>)}
        <button type="button" className="block" aria-label="Xoá số" onClick={() => setPin(pin.slice(0, -1))}>⌫</button>
      </div>
    </div>
  );
}
