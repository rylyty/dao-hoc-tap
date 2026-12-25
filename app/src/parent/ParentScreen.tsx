import { useState } from "react";
import { minutesUsed } from "../engine/dailyLimit";
import { unlockedBlockTypes } from "../engine/rewards";
import { PageFrame } from "../home/PageFrame";
import { useGame, useGameStore } from "../store/GameContext";
import { recentMinutes, withBonus, withExtraMinutes, withLimit } from "./actions";
import { BackupSection } from "./BackupSection";
import { ProgressSection } from "./ProgressSection";
import "./parent.css";

const LIMIT_CHOICES: (number | null)[] = [null, 15, 20, 30, 45, 60];
const EXTRA_MINUTES = 10;
const BONUS_AMOUNTS = [5, 10, 20];

function LimitSection() {
  const store = useGameStore();
  const save = useGame((s) => s.save)!;
  const now = new Date();
  const change = (next: typeof save) => void store.getState().commit(next);
  return (
    <section className="parent-section" aria-label="Giới hạn mỗi ngày">
      <h2>Giới hạn mỗi ngày</h2>
      <p>Hôm nay con đã dùng {minutesUsed(save.usage, now)} phút (cả học và xây).</p>
      <div className="parent-actions" role="group" aria-label="Số phút mỗi ngày">
        {LIMIT_CHOICES.map((c) => (
          <button key={String(c)} type="button" className="block small" aria-pressed={save.settings.dailyLimitMin === c}
                  onClick={() => change(withLimit(store.getState().save!, c))}>{c === null ? "Tắt" : `${c} phút`}</button>
        ))}
      </div>
      <button type="button" className="block warm" onClick={() => change(withExtraMinutes(store.getState().save!, new Date(), EXTRA_MINUTES))}>
        Thêm {EXTRA_MINUTES} phút hôm nay
      </button>
    </section>
  );
}

function MinutesSection() {
  const usage = useGame((s) => s.save!.usage);
  const days = recentMinutes(usage, new Date());
  const most = Math.max(30, ...days.map((d) => d.minutes));
  return (
    <section className="parent-section" aria-label="Phút chơi 14 ngày qua">
      <h2>Phút chơi 14 ngày qua</h2>
      <ul className="minutes">
        {days.map((d) => (
          <li key={d.date} aria-label={`${d.date}: ${d.minutes} phút`}>
            <span className="bar" style={{ height: `${(d.minutes / most) * 100}%` }} />
            <span className="day">{d.date.slice(8)}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}

function BonusSection() {
  const store = useGameStore();
  const manifest = useGame((s) => s.manifest)!;
  const progress = useGame((s) => s.save!.progress);
  const types = unlockedBlockTypes(manifest, progress);
  const names = Object.fromEntries(manifest.block_types.map((b) => [b.id, b.name]));
  const [type, setType] = useState(types[0]);
  const [message, setMessage] = useState<string | null>(null);
  const give = (n: number) => {
    void store.getState().commit(withBonus(store.getState().save!, type, n));
    setMessage(`Đã tặng ${n} khối ${names[type]}.`);
  };
  return (
    <section className="parent-section" aria-label="Tặng khối">
      <h2>Tặng khối</h2>
      <p>Thưởng cho những cố gắng ngoài ứng dụng.</p>
      <div className="parent-actions">
        {types.map((t) => (
          <button key={t} type="button" className="block small" aria-pressed={type === t} onClick={() => setType(t)}>{names[t]}</button>
        ))}
      </div>
      <div className="parent-actions">
        {BONUS_AMOUNTS.map((n) => <button key={n} type="button" className="block go small" onClick={() => give(n)}>Tặng {n} khối</button>)}
      </div>
      {message && <p role="status">{message}</p>}
    </section>
  );
}

/** Everything a parent needs: time limit, progress and mistakes, minutes, bonus blocks, backup, PIN. */
export function ParentScreen({ onHome, onChangePin }: { onHome(): void; onChangePin(): void }) {
  return (
    <PageFrame title="Góc bố mẹ" onHome={onHome}>
      <LimitSection />
      <ProgressSection />
      <MinutesSection />
      <BonusSection />
      <BackupSection />
      <section className="parent-section" aria-label="Mã PIN">
        <h2>Mã PIN</h2>
        <button type="button" className="block small" onClick={onChangePin}>Đổi mã PIN</button>
      </section>
    </PageFrame>
  );
}
