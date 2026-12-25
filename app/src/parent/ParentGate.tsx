import { useState } from "react";
import { PageFrame } from "../home/PageFrame";
import { eraseAll } from "../store/db";
import { useGame, useGameStore } from "../store/GameContext";
import { freshState } from "../store/schema";
import { adultQuestion, isAdultAnswer } from "./adultCheck";
import { checkPin, withPin } from "./pin";
import { PinPad } from "./PinPad";
import "./parent.css";

type Mode = { name: "create"; first?: string } | { name: "enter" } | { name: "forgot" };

/** The way into the parent screen: create a PIN the first time, then enter it; a forgotten PIN means erasing all. */
interface ParentGateProps {
  onOpen(): void;
  onHome(): void;
  /** Change PIN: already inside the parent screen, so go straight to creating a new one. */
  forceCreate?: boolean;
}

export function ParentGate({ onOpen, onHome, forceCreate = false }: ParentGateProps) {
  const store = useGameStore();
  const hasPin = useGame((s) => !!s.save?.settings.pinHash);
  const [mode, setMode] = useState<Mode>(hasPin && !forceCreate ? { name: "enter" } : { name: "create" });
  const [error, setError] = useState<string | null>(null);
  const [adult] = useState(() => adultQuestion());
  const [adultText, setAdultText] = useState("");

  const create = async (pin: string) => {
    if (mode.name !== "create") return;
    if (!mode.first) { setError(null); return setMode({ name: "create", first: pin }); }
    if (mode.first !== pin) { setError("Hai lần nhập không giống nhau. Nhập lại từ đầu nhé."); return setMode({ name: "create" }); }
    const save = store.getState().save!;
    await store.getState().commit({ ...save, settings: await withPin(save.settings, pin) });
    onOpen();
  };

  const enter = async (pin: string) => {
    if (await checkPin(store.getState().save!.settings, pin)) return onOpen();
    setError("Sai mã PIN, thử lại.");
  };

  const eraseEverything = async () => {
    await eraseAll();
    const { manifest } = store.getState();
    await store.getState().commit(freshState(manifest!, new Date()));
    onHome();
  };

  if (mode.name === "forgot") {
    return (
      <PageFrame title="Quên mã PIN" onHome={onHome}>
        <p className="parent-warning">Không có cách lấy lại mã PIN. Muốn đặt mã mới thì phải xoá toàn bộ dữ liệu trên máy này:
          tiến độ, khối, hòn đảo và huy hiệu. Nếu có bản sao lưu, bố mẹ có thể khôi phục sau.</p>
        <label className="adult-check">
          <span>Để chắc là bố mẹ: {adult.a} × {adult.b} = ?</span>
          <input type="text" inputMode="numeric" autoComplete="off" value={adultText}
                 aria-label={`Bố mẹ trả lời: ${adult.a} nhân ${adult.b} bằng bao nhiêu?`}
                 onChange={(e) => setAdultText(e.target.value)} />
        </label>
        <div className="parent-actions">
          <button type="button" className="block go" onClick={() => setMode({ name: "enter" })}>Không xoá</button>
          <button type="button" className="block danger" disabled={!isAdultAnswer(adult, adultText)} onClick={eraseEverything}>
            Xoá toàn bộ dữ liệu
          </button>
        </div>
      </PageFrame>
    );
  }

  const creating = mode.name === "create";
  return (
    <PageFrame title="Bố mẹ" onHome={onHome}>
      <section className="gate">
        <h2>{creating ? "Tạo mã PIN cho bố mẹ" : "Nhập mã PIN của bố mẹ"}</h2>
        <p>{creating ? (mode.first ? "Nhập lại mã PIN một lần nữa." : "Chọn 4 chữ số mà con không biết.") : "Phần này dành cho bố mẹ."}</p>
        {error && <p className="gate-error" role="alert">{error}</p>}
        <PinPad key={creating ? `c-${mode.first ?? ""}` : "e"} onComplete={(pin) => void (creating ? create(pin) : enter(pin))} />
        {!creating && <button type="button" className="link" onClick={() => setMode({ name: "forgot" })}>Quên mã PIN?</button>}
      </section>
    </PageFrame>
  );
}
