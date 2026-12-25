# Playtest checklist

Play one session with him (island + one lesson round, ideally a second day for warm-ups). Watch, don't
help unless he is stuck for more than a minute. Then note what you saw at the top of `app/src/engine/tuning.ts`
and change the matching number.

| What you see | Number to change (`tuning.ts`) |
|---|---|
| He breezes through a level and gets bored | `PASS_CORRECT` / `PASS_WINDOW` up (e.g. 5 of 6) |
| He gets stuck and upset at a level | `WRONG_STREAK_STEP_BACK` down to 1, or `STEP_BACK_QUESTIONS` up |
| A round feels too long before he can build | `ROUND_SIZE` down (e.g. 4) |
| He runs out of blocks and stops learning | `BLOCKS_CORRECT` up, or `STARTER_BLOCKS_EACH` up |
| He hoards blocks and never needs to learn | `BLOCKS_CORRECT` / `BLOCKS_LEVEL_PASS` down |
| His tower hits the ceiling | `MAX_HEIGHT` up |
| The 5-minute warning comes too late/early | `LIMIT_WARNING_MIN` |

Also check, and tell me anything that feels off:

- Voice: tap 🔊 on a question. Is the Vietnamese voice clear? (Settings → Accessibility → Spoken Content →
  Voices → Vietnamese, download the enhanced voice if it sounds robotic.)
- Can he place a block with one tap, and remove with a long press, without help?
- Does he understand the hint picture after two wrong answers?
- Questions: any that are confusing, wrong, or badly worded → in **Bố mẹ → Tiến độ**, open the mistakes
  and tap **Báo câu này sai**; it disappears from his lessons.
