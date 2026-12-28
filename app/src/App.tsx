import { useEffect, useRef, useState } from "react";
import { loadManifest } from "./content/manifest";
import { loadWorld } from "./world/world";
import { pickWarmups, type WarmupRef } from "./engine/picker";
import { nextLesson } from "./engine/unlock";
import { countsAsPlay, dateKey, limitState, minutesUsed, showsGoodbye } from "./engine/dailyLimit";
import { LIMIT_WARNING_MIN, WARMUP_QUESTIONS } from "./engine/tuning";
import { BigChallenge } from "./challenge/BigChallenge";
import { CollectionBook } from "./home/CollectionBook";
import { Goodbye } from "./home/Goodbye";
import { Home, type Page } from "./home/Home";
import { Toasts } from "./home/Toasts";
import { TopicMap } from "./home/TopicMap";
import { TrophyHall } from "./home/TrophyHall";
import { LessonPlayer } from "./lesson/LessonPlayer";
import { ParentGate } from "./parent/ParentGate";
import { ParentScreen } from "./parent/ParentScreen";
import { loadSave, requestPersistence, saveState } from "./store/db";
import { createGame } from "./store/game";
import { GameProvider, useGame, useGameStore, type GameStore } from "./store/GameContext";

type Screen = { name: "home" } | { name: Page } | { name: "parent-gate"; changePin?: boolean } | { name: "parent" } | { name: "challenge"; set: string }
  | { name: "lesson"; lessonId: string; warmups: WarmupRef[] };

const MINUTE_MS = 60_000;

async function boot(): Promise<GameStore> {
  const [manifest, world] = await Promise.all([loadManifest(), loadWorld()]);
  const save = await loadSave(manifest, new Date());
  const game = createGame({ save: saveState, now: () => new Date() });
  game.getState().start(manifest, save, world);
  await game.getState().commit(save);
  void requestPersistence().catch(() => false);
  return game;
}

/** Counts a played minute while the app is on screen and `counting` (play time, not parent or goodbye time). */
function useMinuteClock(countingRef: { readonly current: boolean }): Date {
  const store = useGameStore();
  const [now, setNow] = useState(() => new Date());
  useEffect(() => {
    const id = window.setInterval(() => {
      setNow(new Date());
      if (document.visibilityState === "visible" && countingRef.current) void store.getState().tick();
    }, MINUTE_MS);
    const wake = () => setNow(new Date());
    document.addEventListener("visibilitychange", wake);
    return () => { window.clearInterval(id); document.removeEventListener("visibilitychange", wake); };
  }, [store]);
  return now;
}

function Game() {
  const manifest = useGame((s) => s.manifest)!;
  const save = useGame((s) => s.save)!;
  const [screen, setScreen] = useState<Screen>({ name: "home" });
  const warmedUp = useRef(false);
  const home = () => setScreen({ name: "home" });
  const counting = useRef(true);
  const now = useMinuteClock(counting);
  const extra = save.extraMinutes[dateKey(now)] ?? 0;
  const limit = limitState(save.usage, save.settings.dailyLimitMin, extra, now);
  const left = (save.settings.dailyLimitMin ?? 0) + extra - minutesUsed(save.usage, now);
  const parentScreens = screen.name === "parent" || screen.name === "parent-gate";
  counting.current = countsAsPlay(screen.name, limit);

  const learn = (chosen?: string) => {
    const lessonId = chosen ?? nextLesson(manifest, save.progress);
    if (!lessonId) return setScreen({ name: "map" });
    const warmups = warmedUp.current ? [] : pickWarmups(manifest, save.progress, Math.random, WARMUP_QUESTIONS, save.review);
    warmedUp.current = true;
    setScreen({ name: "lesson", lessonId, warmups });
  };

  const banner = limit === "warn" && !parentScreens
    ? <p className="limit-banner" role="status">Còn {Math.min(left, LIMIT_WARNING_MIN)} phút nữa là hết giờ hôm nay.</p>
    : null;
  const parentDoor = () => setScreen({ name: "parent-gate" });
  if (showsGoodbye(screen.name, limit)) return <Goodbye onParent={parentDoor} />;
  return <>{banner}{renderScreen()}</>;

  function renderScreen() {
  switch (screen.name) {
    case "lesson":
      return <LessonPlayer key={screen.lessonId} lessonId={screen.lessonId} warmups={screen.warmups} onExit={home}
                           timeUp={limit === "over"} />;
    case "challenge":
      return <BigChallenge key={screen.set} setId={screen.set} onExit={home} />;
    case "parent-gate":
      return <ParentGate key={String(screen.changePin)} forceCreate={screen.changePin} onOpen={() => setScreen({ name: "parent" })} onHome={home} />;
    case "parent":
      return <ParentScreen onHome={home} onChangePin={() => setScreen({ name: "parent-gate", changePin: true })} />;
    case "map":
      return <TopicMap onPlay={learn} onHome={home} onChallenge={(set) => setScreen({ name: "challenge", set })} />;
    case "collection":
      return <CollectionBook onHome={home} />;
    case "trophies":
      return <TrophyHall onHome={home} />;
    default:
      return <Home onLearn={() => learn()} onOpen={(page) => setScreen({ name: page })} onParent={parentDoor} />;
  }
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
