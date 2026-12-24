import type { ReactNode } from "react";
import "./home.css";

/** A page over the sky: back-home block, a title, and the content on a cloud panel. */
export function PageFrame({ title, onHome, children }: { title: string; onHome(): void; children: ReactNode }) {
  return (
    <main className="page">
      <header className="page-bar">
        <button type="button" className="block home" aria-label="Về nhà" onClick={onHome}>⌂</button>
        <h1>{title}</h1>
      </header>
      <div className="page-panel">{children}</div>
    </main>
  );
}
