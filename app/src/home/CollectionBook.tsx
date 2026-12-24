import { useGame } from "../store/GameContext";
import { CreatureFace } from "./Mascot";
import { PageFrame } from "./PageFrame";
import { creatureShelf } from "./progressView";

/** One friend per skill; mastering the skill brings the friend to the island. */
export function CollectionBook({ onHome }: { onHome(): void }) {
  const manifest = useGame((s) => s.manifest)!;
  const found = useGame((s) => s.save!.creatures);
  const shelf = creatureShelf(manifest, found);
  return (
    <PageFrame title="Bộ sưu tập" onHome={onHome}>
      <p className="page-lead">Con đã gặp {found.length} trên {shelf.length} bạn.</p>
      <ul className="collection">
        {shelf.map((c) => (
          <li key={c.id} data-found={String(c.found)} className={c.found ? "found" : ""}>
            <CreatureFace color={c.color} hidden={!c.found} />
            <span className="creature-name">{c.found ? c.name : "Chưa gặp"}</span>
            <span className="creature-skill">{c.skill}</span>
          </li>
        ))}
      </ul>
    </PageFrame>
  );
}
