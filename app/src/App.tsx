import { useEffect, useRef, useState } from "react";
import { loadManifest } from "./content/manifest";
import { pickWarmups, type WarmupRef } from "./engine/picker";
import { nextLesson } from "./engine/unlock";
import { LessonPlayer } from "./lesson/LessonPlayer";
import { loadRaw, requestPersistence, saveState } from "./store/db";
import { createGame } from "./store/game";
import { GameProvider, useGame, type GameStore } from "./store/GameContext";
import { migrate } from "./store/schema";

type Screen = { name: "home" } | { name: "lesson"; lessonId: string; warmups: WarmupRef[] };

async function boot(): Promise<GameStore> {
  const manifest = await loadManifest();
  const save = migrate(await loadRaw(), manifest, new Date());
  const game = createGame({ save: saveState, now: () => new Date() });
  game.getState().start(manifest, save);
  await game.getState().commit(save);
  void requestPersistence().catch(() => false);
  return game;
}

/** Temporary home until the island home screen (Task 12): one big button to the next lesson. */
function Home({ onLearn }: { onLearn(): void }) {
  const title = useGame((s) => s.manifest?.title ?? "");
  return (
    <main className="screen-message">
      <h1>{title}</h1>
      <button type="button" className="block go" onClick={onLearn}>Học ▶</button>
    </main>
  );
}

function Game() {
  const manifest = useGame((s) => s.manifest)!;
  const save = useGame((s) => s.save)!;
  const [screen, setScreen] = useState<Screen>({ name: "home" });
  const warmedUp = useRef(false);

  const learn = () => {
    const lessonId = nextLesson(manifest, save.progress);
    if (!lessonId) return;
    const warmups = warmedUp.current ? [] : pickWarmups(manifest, save.progress, Math.random);
    warmedUp.current = true;
    setScreen({ name: "lesson", lessonId, warmups });
  };

  if (screen.name === "lesson") {
    return <LessonPlayer key={screen.lessonId} lessonId={screen.lessonId} warmups={screen.warmups}
                         onExit={() => setScreen({ name: "home" })} />;
  }
  return <Home onLearn={learn} />;
}

export default function App() {
  const [store, setStore] = useState<GameStore | null>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    boot().then(setStore).catch(() => setFailed(true));
  }, []);
  if (failed) return <p className="screen-message">Không mở được bài học. Kiểm tra mạng rồi mở lại ứng dụng.</p>;
  if (!store) return <p className="screen-message">Đang mở đảo…</p>;
  return <GameProvider store={store}><Game /></GameProvider>;
}
