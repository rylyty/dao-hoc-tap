import { useGame } from "../store/GameContext";
import { Mascot } from "./Mascot";
import "./home.css";

/** Shown once today's time is used up, until tomorrow or until a parent adds time. */
export function Goodbye({ onParent }: { onParent(): void }) {
  const stage = useGame((s) => s.save?.profile.mascotStage ?? 0);
  return (
    <main className="goodbye">
      <Mascot stage={stage} size={160} mood="kind" />
      <h1>Hẹn con ngày mai nhé!</h1>
      <p>Hôm nay con đã học và xây đủ rồi. Đảo của con đã được lưu.</p>
      <button type="button" className="block parent-door" onClick={onParent}>Bố mẹ</button>
    </main>
  );
}
