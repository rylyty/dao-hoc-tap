import { useEffect, useRef, useState } from "react";
import { loadManifest } from "./content/manifest";
import { pickWarmups, type WarmupRef } from "./engine/picker";
import { nextLesson } from "./engine/unlock";
import { CollectionBook } from "./home/CollectionBook";
import { Home, type Page } from "./home/Home";
import { Toasts } from "./home/Toasts";
import { TopicMap } from "./home/TopicMap";
import { TrophyHall } from "./home/TrophyHall";
import { LessonPlayer } from "./lesson/LessonPlayer";
import { loadRaw, requestPersistence, saveState } from "./store/db";
import { createGame } from "./store/game";
import { GameProvider, useGame, type GameStore } from "./store/GameContext";
import { migrate } from "./store/schema";

type Screen = { name: "home" } | { name: Page } | { name: "lesson"; lessonId: string; warmups: WarmupRef[] };

async function boot(): Promise<GameStore> {
  const manifest = await loadManifest();
  const save = migrate(await loadRaw(), manifest, new Date());
  const game = createGame({ save: saveState, now: () => new Date() });
  game.getState().start(manifest, save);
  await game.getState().commit(save);
  void requestPersistence().catch(() => false);
  return game;
}

function Game() {
  const manifest = useGame((s) => s.manifest)!;
  const save = useGame((s) => s.save)!;
  const [screen, setScreen] = useState<Screen>({ name: "home" });
  const warmedUp = useRef(false);
  const home = () => setScreen({ name: "home" });

  const learn = (chosen?: string) => {
    const lessonId = chosen ?? nextLesson(manifest, save.progress);
    if (!lessonId) return setScreen({ name: "map" });
    const warmups = warmedUp.current ? [] : pickWarmups(manifest, save.progress, Math.random);
    warmedUp.current = true;
    setScreen({ name: "lesson", lessonId, warmups });
  };

  switch (screen.name) {
    case "lesson":
      return <LessonPlayer key={screen.lessonId} lessonId={screen.lessonId} warmups={screen.warmups} onExit={home} />;
    case "map":
      return <TopicMap onPlay={learn} onHome={home} />;
    case "collection":
      return <CollectionBook onHome={home} />;
    case "trophies":
      return <TrophyHall onHome={home} />;
    default:
      return <Home onLearn={() => learn()} onOpen={(page) => setScreen({ name: page })} />;
  }
}

export default function App() {
  const [store, setStore] = useState<GameStore | null>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    boot().then(setStore).catch(() => setFailed(true));
  }, []);
  if (failed) return <p className="screen-message">Không mở được bài học. Kiểm tra mạng rồi mở lại ứng dụng.</p>;
  if (!store) return <p className="screen-message">Đang mở đảo…</p>;
  return (
    <GameProvider store={store}>
      <Game />
      <Toasts />
    </GameProvider>
  );
}
