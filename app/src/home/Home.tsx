import { IslandView } from "../island/IslandView";
import { speak } from "../lesson/speech";
import { useGame } from "../store/GameContext";
import { Mascot } from "./Mascot";
import { mascotLine } from "./progressView";
import "./home.css";

export type Page = "map" | "collection" | "trophies";

interface HomeProps {
  onLearn(): void;
  onOpen(page: Page): void;
  onParent(): void;
}

/** Home is his island: Mây with a tip, the way to the next lesson, and the books of what he has won. */
export function Home({ onLearn, onOpen, onParent }: HomeProps) {
  const manifest = useGame((s) => s.manifest)!;
  const save = useGame((s) => s.save)!;
  const line = mascotLine(manifest, save);
  const topBar = (
    <header className="home-bar">
      <div className="home-row">
        <button type="button" className="mascot-button" aria-label="Mây đọc" onClick={() => speak(line.text)}>
          <Mascot stage={save.profile.mascotStage} />
        </button>
        <p className="bubble" role="note" aria-label="Mây nói">{line.text}</p>
        <button type="button" className={`block go learn${line.suggestLesson ? " nudge" : ""}`} onClick={onLearn}>Học ▶</button>
      </div>
      <nav className="home-nav" aria-label="Sổ của con">
        <button type="button" className="block" onClick={() => onOpen("map")}>Bản đồ</button>
        <button type="button" className="block" onClick={() => onOpen("collection")}>Bộ sưu tập</button>
        <button type="button" className="block" onClick={() => onOpen("trophies")}>Phòng cúp</button>
        <span className="stars" aria-label={`${save.stars} ngôi sao`}>★ {save.stars}</span>
        <button type="button" className="block small parent-door" onClick={onParent}>Bố mẹ</button>
      </nav>
    </header>
  );
  return <IslandView topBar={topBar} />;
}
