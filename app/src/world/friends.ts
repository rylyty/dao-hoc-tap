import type { Manifest } from "../content/manifest";
import type { World } from "./world";

/** The area a friend lives in: the area of the first topic that teaches its skill, while that area is open;
 * otherwise the start forest. */
export function friendHome(manifest: Manifest, w: World, open: Set<string>, skillId: string): string {
  const topic = manifest.topics.find((t) => t.lessons.some((l) => l.skills.includes(skillId)));
  const area = topic && w.areas.find((a) => a.topic === topic.id);
  return area && open.has(area.id) ? area.id : "start";
}
