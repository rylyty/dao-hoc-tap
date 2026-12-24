/** Mây, the app's guide: a small round cloud creature (original design). Gains an accessory per topic mastered. */
interface MascotProps {
  stage: number;
  size?: number;
  mood?: "happy" | "kind";
}

export function Mascot({ stage, size = 88, mood = "happy" }: MascotProps) {
  return (
    <svg width={size} height={size} viewBox="0 0 100 100" aria-hidden="true" className="mascot">
      {stage >= 3 && (
        <g>
          {[30, 42, 54, 66].map((x, i) => <circle key={x} cx={x + 2} cy={i % 2 ? 22 : 25} r="6" fill={["#ff9ec7", "#ffd84d", "#9fd8ff", "#ff9ec7"][i]} />)}
        </g>
      )}
      {stage >= 1 && stage < 3 && (
        <g>
          <path d="M50 28 C50 18 50 14 50 10" stroke="#3d8f30" strokeWidth="3" fill="none" />
          <ellipse cx="44" cy="12" rx="7" ry="4" fill="#5bbf4a" transform="rotate(-25 44 12)" />
          <ellipse cx="56" cy="12" rx="7" ry="4" fill="#5bbf4a" transform="rotate(25 56 12)" />
        </g>
      )}
      <path d="M22 78 C8 78 6 58 20 55 C16 38 36 28 46 38 C52 22 78 26 76 44 C92 44 94 70 80 76 C78 80 26 80 22 78 Z"
            fill="#ffffff" stroke="#1e3a5f" strokeWidth="3" />
      {stage >= 2 && <path d="M26 72 C40 80 64 80 78 72 L76 80 C62 86 40 86 28 80 Z" fill="#ff8a5c" stroke="#1e3a5f" strokeWidth="2" />}
      <ellipse cx="38" cy="56" rx="4.5" ry={mood === "happy" ? 6 : 5} fill="#1e3a5f" />
      <ellipse cx="62" cy="56" rx="4.5" ry={mood === "happy" ? 6 : 5} fill="#1e3a5f" />
      <circle cx="30" cy="64" r="4" fill="#ffb3c7" opacity="0.8" />
      <circle cx="70" cy="64" r="4" fill="#ffb3c7" opacity="0.8" />
      {mood === "happy"
        ? <path d="M43 64 Q50 72 57 64" stroke="#1e3a5f" strokeWidth="3" fill="none" strokeLinecap="round" />
        : <path d="M44 67 Q50 64 56 67" stroke="#1e3a5f" strokeWidth="3" fill="none" strokeLinecap="round" />}
    </svg>
  );
}

/** A creature from the collection: a round friend in its colour. */
export function CreatureFace({ color, size = 72, hidden = false }: { color: string; size?: number; hidden?: boolean }) {
  return (
    <svg width={size} height={size} viewBox="0 0 100 100" aria-hidden="true">
      <ellipse cx="50" cy="58" rx="36" ry="32" fill={hidden ? "#c9d6e2" : color} stroke="#1e3a5f" strokeWidth="3" />
      <ellipse cx="30" cy="30" rx="9" ry="13" fill={hidden ? "#c9d6e2" : color} stroke="#1e3a5f" strokeWidth="3" />
      <ellipse cx="70" cy="30" rx="9" ry="13" fill={hidden ? "#c9d6e2" : color} stroke="#1e3a5f" strokeWidth="3" />
      {hidden
        ? <text x="50" y="70" textAnchor="middle" fontSize="34" fontWeight="800" fill="#4d6b8a">?</text>
        : <>
            <circle cx="40" cy="54" r="5" fill="#1e3a5f" />
            <circle cx="60" cy="54" r="5" fill="#1e3a5f" />
            <path d="M44 66 Q50 72 56 66" stroke="#1e3a5f" strokeWidth="3" fill="none" strokeLinecap="round" />
          </>}
    </svg>
  );
}
