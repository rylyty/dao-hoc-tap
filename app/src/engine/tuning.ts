/** Every tunable number in the game, with the spec's defaults. Change here after watching him play:
 * docs/playtest.md lists what to watch for and which number each observation moves. Playtest notes: (none yet). */

/** A level passes when this many of the last PASS_WINDOW answers are correct. */
export const PASS_CORRECT = 4;
export const PASS_WINDOW = 5;
/** Wrong answers in a row that trigger a step back to the easier level. */
export const WRONG_STREAK_STEP_BACK = 2;
/** Questions played at the easier level, with the picture hint, during a step back. */
export const STEP_BACK_QUESTIONS = 3;
/** Questions in one round before he can choose to keep going or go build. */
export const ROUND_SIZE = 5;
/** Warm-up questions from mastered lessons at the start of a session. */
export const WARMUP_QUESTIONS = 2;

/** Blocks for a correct answer, and for a correct answer during a step back (hint on). */
export const BLOCKS_CORRECT = 2;
export const BLOCKS_CORRECT_HINTED = 1;
/** Bonus for passing a level. */
export const BLOCKS_LEVEL_PASS = 10;
export const STARS_LEVEL_PASS = 1;
/** Bonus for mastering a whole topic. */
export const BLOCKS_TOPIC_MASTERED = 20;

/** Daily limit: warning this many minutes before the end. */
export const LIMIT_WARNING_MIN = 5;
/** Picker avoids repeating any of the last N questions it served from the same pool. */
export const RECENT_AVOID = 10;

/** Starter pile of each starter block type on a new island. */
export const STARTER_BLOCKS_EACH = 10;
/** Island limits: blocks stack at most MAX_HEIGHT high, counted from the ground under them (hills are 0–3). */
export const MAX_HEIGHT = 12;
/** Undo reaches back through a whole visit to the island: more actions than he can make in one sitting. */
export const UNDO_DEPTH = 1000;
