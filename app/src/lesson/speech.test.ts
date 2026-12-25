import { describe, expect, it, vi } from "vitest";
import { pickVietnameseVoice, speak, speakableText } from "./speech";

const voice = (lang: string, name: string, localService = true) => ({ lang, name, localService }) as SpeechSynthesisVoice;

describe("read aloud", () => {
  it("reads blanks and signs as words", () => {
    expect(speakableText("Điền dấu >, <, = : 22 [ ] 22")).toBe("Điền dấu lớn hơn, bé hơn, bằng : 22 chỗ trống 22");
    expect(speakableText("6 + 6 - 2 = [ ]")).toBe("6 cộng 6 trừ 2 bằng chỗ trống");
  });

  it("reads multiplying, dividing and the textbook minus sign as words, but not a colon in a sentence", () => {
    expect(speakableText("4 × [ ] = 20")).toBe("4 nhân chỗ trống bằng 20");
    expect(speakableText("[ ] : 2 = 7")).toBe("chỗ trống chia 2 bằng 7");
    expect(speakableText("Điền dấu >, <, = : 10 : 2 [ ] 4")).toBe("Điền dấu lớn hơn, bé hơn, bằng : 10 chia 2 chỗ trống 4");
    expect(speakableText("56 − 36 = [ ]")).toBe("56 trừ 36 bằng chỗ trống");
    expect(speakableText("Số 687 đọc là:")).toBe("Số 687 đọc là:");
  });

  it("prefers a Vietnamese voice installed on the device", () => {
    const voices = [voice("en-US", "Samantha"), voice("vi-VN", "Online", false), voice("vi-VN", "Linh")];
    expect(pickVietnameseVoice(voices)?.name).toBe("Linh");
    expect(pickVietnameseVoice([voice("en-US", "Samantha")])).toBeNull();
  });

  it("cancels what is playing and speaks in Vietnamese at a slower rate", () => {
    const synth = { cancel: vi.fn(), speak: vi.fn(), getVoices: () => [voice("vi-VN", "Linh")] };
    const made: { text: string; lang?: string; rate?: number; voice?: SpeechSynthesisVoice | null }[] = [];
    const Utterance = function (this: (typeof made)[number], text: string) { this.text = text; made.push(this); } as unknown as typeof SpeechSynthesisUtterance;
    expect(speak("3 + 4 = [ ]", synth as unknown as SpeechSynthesis, Utterance)).toBe(true);
    expect(synth.cancel).toHaveBeenCalled();
    expect(synth.speak).toHaveBeenCalledTimes(1);
    expect(made[0]).toMatchObject({ text: "3 cộng 4 bằng chỗ trống", lang: "vi-VN", rate: 0.85 });
    expect(made[0].voice?.name).toBe("Linh");
  });

  it("does nothing and reports false where speech is not available", () => {
    expect(speak("1 + 1", undefined)).toBe(false);
  });
});
