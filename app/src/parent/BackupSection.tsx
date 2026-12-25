import { useState } from "react";
import { useGameStore } from "../store/GameContext";
import type { SaveState } from "../store/schema";
import { backupFileName, exportBackup, parseBackup, restoreInto } from "./backup";

/** Save progress to a file (Files app / iCloud) and bring it back. */
export function BackupSection() {
  const store = useGameStore();
  const [pending, setPending] = useState<SaveState | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  const download = () => {
    const now = new Date();
    const blob = new Blob([exportBackup(store.getState().save!, now)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = backupFileName(now);
    a.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    setMessage("Đã tạo tệp sao lưu. Hãy lưu nó vào Tệp hoặc iCloud.");
  };

  const choose = async (file: File | undefined) => {
    if (!file) return;
    try {
      setPending(parseBackup(await file.text(), store.getState().manifest!, new Date()));
      setMessage("Tệp hợp lệ. Khôi phục sẽ thay toàn bộ tiến độ hiện tại.");
    } catch (e) {
      setPending(null);
      setMessage(e instanceof Error ? e.message : "Không đọc được tệp.");
    }
  };

  const restore = async () => {
    if (!pending) return;
    await store.getState().commit(restoreInto(store.getState().save!, pending));
    setPending(null);
    setMessage("Đã khôi phục tiến độ từ bản sao lưu.");
  };

  return (
    <section className="parent-section" aria-label="Sao lưu">
      <h2>Sao lưu</h2>
      <p>Tiến độ chỉ nằm trên máy này. Thỉnh thoảng hãy tải một bản sao lưu.</p>
      <div className="parent-actions">
        <button type="button" className="block go" onClick={download}>Tải bản sao lưu</button>
        <label className="file-pick">
          <span>Chọn tệp sao lưu</span>
          <input type="file" accept="application/json,.json" aria-label="Chọn tệp sao lưu" onChange={(e) => void choose(e.target.files?.[0])} />
        </label>
        {pending && <button type="button" className="block warm" onClick={() => void restore()}>Khôi phục từ tệp này</button>}
      </div>
      {message && <p role="status">{message}</p>}
    </section>
  );
}
