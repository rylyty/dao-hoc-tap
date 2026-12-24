import { useEffect, useState } from "react";
import { useGameStore } from "../store/GameContext";
import { rewardNames } from "./progressView";

const TOAST_MS = 4500;
interface Toast { id: number; text: string }

/** Announces new badges and creatures on any screen. */
export function Toasts() {
  const store = useGameStore();
  const [toasts, setToasts] = useState<Toast[]>([]);
  useEffect(() => {
    let n = 0;
    return store.subscribe((state, prev) => {
      if (!state.save || !prev.save || !state.manifest) return;
      const badges = state.save.badges.filter((b) => !prev.save!.badges.includes(b));
      const creatures = state.save.creatures.filter((c) => !prev.save!.creatures.includes(c));
      const lines = rewardNames(state.manifest, badges, creatures);
      if (lines.length === 0) return;
      const added = lines.map((text) => ({ id: ++n, text }));
      setToasts((t) => [...t, ...added]);
      window.setTimeout(() => setToasts((t) => t.filter((x) => !added.includes(x))), TOAST_MS);
    });
  }, [store]);
  return (
    <div className="toasts">
      {toasts.map((t) => <p key={t.id} className="toast" role="status">{t.text}</p>)}
    </div>
  );
}
