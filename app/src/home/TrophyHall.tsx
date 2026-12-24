import { useGame } from "../store/GameContext";
import { PageFrame } from "./PageFrame";
import { badgeShelf } from "./progressView";

/** Every badge he can earn; won ones shine, the rest wait as outlines. */
export function TrophyHall({ onHome }: { onHome(): void }) {
  const manifest = useGame((s) => s.manifest)!;
  const badges = useGame((s) => s.save!.badges);
  const shelf = badgeShelf(manifest, badges);
  const won = shelf.filter((b) => b.earned).length;
  return (
    <PageFrame title="Phòng cúp" onHome={onHome}>
      <p className="page-lead">Con đã có {won} trên {shelf.length} huy hiệu.</p>
      <ul className="trophies">
        {shelf.map((b) => (
          <li key={b.id} data-earned={String(b.earned)} className={`trophy${b.big ? " big" : ""}${b.earned ? " earned" : ""}`}>
            <span className="medal" aria-hidden="true">{b.earned ? (b.big ? "★" : b.title.replace(/\D/g, "")) : "?"}</span>
            <span className="trophy-name">{b.title}</span>
            <span className="trophy-detail">{b.detail}</span>
          </li>
        ))}
      </ul>
    </PageFrame>
  );
}
