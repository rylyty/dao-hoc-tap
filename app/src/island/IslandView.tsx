import { useMemo, useState } from "react";
import { unlockedBlockTypes } from "../engine/rewards";
import { useGame, useGameStore } from "../store/GameContext";
import { IslandScene } from "./IslandScene";
import { landCells, place, remove, undo, type IslandState, type Pos, type Refusal, type Result } from "./voxel";
import "./island.css";

interface IslandViewProps {
  onLearn(): void;
  onHome(): void;
}

function refusalText(reason: Refusal, blockName: string): string | null {
  if (reason === "no-blocks") return `Hết khối ${blockName}. Học thêm để có khối nhé!`;
  if (reason === "outside") return "Chỉ xây được trên đất của đảo.";
  if (reason === "too-high") return "Cao quá rồi! Tối đa 12 tầng.";
  if (reason === "nothing-to-undo") return "Chưa có gì để hoàn tác.";
  return null;
}

/** His island: tap to place the chosen block, hold to take one back, two fingers to spin and zoom. */
export function IslandView({ onLearn, onHome }: IslandViewProps) {
  const store = useGameStore();
  const manifest = useGame((s) => s.manifest)!;
  const save = useGame((s) => s.save)!;
  const [history, setHistory] = useState<IslandState["history"]>([]);
  const [message, setMessage] = useState<string | null>(null);
  const types = useMemo(() => {
    const unlocked = unlockedBlockTypes(manifest, save.progress);
    const held = Object.keys(save.inventory).filter((t) => (save.inventory[t] ?? 0) > 0 && !unlocked.includes(t));
    return [...unlocked, ...held];
  }, [manifest, save.progress, save.inventory]);
  const [selected, setSelected] = useState(types[0]);
  const land = useMemo(() => landCells(save.landPatches), [save.landPatches]);
  const info = Object.fromEntries(manifest.block_types.map((b) => [b.id, b]));
  const colors = Object.fromEntries(manifest.block_types.map((b) => [b.id, b.color]));

  const apply = (act: (s: IslandState) => Result) => {
    const current = store.getState().save!;
    const result = act({ blocks: current.island, inventory: current.inventory, history });
    if (!result.ok) {
      setMessage(refusalText(result.reason, info[selected]?.name ?? selected));
      return;
    }
    setMessage(null);
    setHistory(result.state.history);
    void store.getState().commit({ ...current, island: result.state.blocks, inventory: result.state.inventory });
  };

  const count = Object.keys(save.island).length;
  return (
    <main className="island-screen">
      <header className="island-bar">
        <button type="button" className="block home" aria-label="Về nhà" onClick={onHome}>⌂</button>
        <h1>Đảo của con</h1>
        <p className="island-count" aria-live="polite">{count} khối trên đảo</p>
        <button type="button" className="block go" onClick={onLearn}>Học ▶</button>
      </header>

      <IslandScene blocks={save.island} land={land} colors={colors}
                   onPlace={(pos: Pos) => apply((s) => place(s, pos, selected, land))}
                   onRemove={(pos: Pos) => apply((s) => remove(s, pos))} />

      {message && <p className="island-message" role="status">{message}</p>}

      <footer className="hotbar">
        <div role="group" aria-label="Chọn khối" className="hotbar-blocks">
          {types.map((t) => (
            <button key={t} type="button" className="block slot" aria-pressed={selected === t} onClick={() => setSelected(t)}
                    style={{ "--swatch": info[t]?.color ?? "#fff" } as React.CSSProperties}>
              <span className="swatch" aria-hidden="true" />
              <span className="slot-name">{info[t]?.name ?? t}</span>
              <span className="slot-count">{save.inventory[t] ?? 0}</span>
            </button>
          ))}
        </div>
        <button type="button" className="block warm undo" onClick={() => apply(undo)}>Hoàn tác</button>
      </footer>
    </main>
  );
}
