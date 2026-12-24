import { createContext, useContext, type ReactNode } from "react";
import { useStore } from "zustand";
import type { createGame, GameState } from "./game";

export type GameStore = ReturnType<typeof createGame>;

const GameContext = createContext<GameStore | null>(null);

export function GameProvider({ store, children }: { store: GameStore; children: ReactNode }) {
  return <GameContext.Provider value={store}>{children}</GameContext.Provider>;
}

export function useGameStore(): GameStore {
  const store = useContext(GameContext);
  if (!store) throw new Error("useGameStore outside GameProvider");
  return store;
}

export function useGame<T>(select: (s: GameState) => T): T {
  return useStore(useGameStore(), select);
}
