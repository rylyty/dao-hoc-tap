/** Read-aloud through the browser's built-in Vietnamese voice (Web Speech API). No network needed on iPad. */

export const SPEECH_RATE = 0.85;
const WORDS: [RegExp, string][] = [
  // ":" divides only between a number or blank and another ("10 : 2", "[ ] : 5"), not after "Điền dấu … =" or "đọc là"
  [/(\d|\]) : (?=\d|\[)/g, "$1 chia "],
  [/\[ \]/g, "chỗ trống"],
  [/×/g, "nhân"],
  [/ − /g, " trừ "],
  [/>/g, "lớn hơn"],
  [/</g, "bé hơn"],
  [/=/g, "bằng"],
  [/\+/g, "cộng"],
  [/ - /g, " trừ "],
];

export function speakableText(text: string): string {
  return WORDS.reduce((t, [re, word]) => t.replace(re, word), text);
}

/** A Vietnamese voice, preferring one installed on the device (works offline). */
export function pickVietnameseVoice(voices: readonly SpeechSynthesisVoice[]): SpeechSynthesisVoice | null {
  const vi = voices.filter((v) => v.lang.toLowerCase().replace("_", "-").startsWith("vi"));
  return vi.find((v) => v.localService) ?? vi[0] ?? null;
}

export function vietnameseVoices(synth: SpeechSynthesis | undefined = globalThis.speechSynthesis): SpeechSynthesisVoice[] {
  return synth ? synth.getVoices().filter((v) => v.lang.toLowerCase().startsWith("vi")) : [];
}

/** Speak text in Vietnamese, stopping anything already playing. False when speech is unavailable. */
export function speak(
  text: string,
  synth: SpeechSynthesis | undefined = globalThis.speechSynthesis,
  Utterance: typeof SpeechSynthesisUtterance | undefined = globalThis.SpeechSynthesisUtterance,
): boolean {
  if (!synth || !Utterance) return false;
  synth.cancel();
  const u = new Utterance(speakableText(text));
  u.lang = "vi-VN";
  u.rate = SPEECH_RATE;
  u.voice = pickVietnameseVoice(synth.getVoices());
  synth.speak(u);
  return true;
}
