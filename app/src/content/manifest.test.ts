import { describe, expect, it } from "vitest";
import { parseManifest, parsePool } from "./manifest";
import { manifestFixture } from "../test/fixtures";

describe("content parsing", () => {
  it("accepts a well-formed manifest", () => {
    expect(parseManifest(manifestFixture()).topics).toHaveLength(2);
  });

  it("rejects a manifest without topics or with the wrong schema version", () => {
    expect(() => parseManifest({ schema_version: 1 })).toThrow(/manifest/);
    expect(() => parseManifest({ ...manifestFixture(), schema_version: 2 })).toThrow(/schema/);
    expect(() => parseManifest(null)).toThrow();
  });

  it("rejects a pool whose questions are not a list", () => {
    expect(() => parsePool({ lesson: "L1", level: 1, questions: "x" })).toThrow(/pool/);
    expect(parsePool({ lesson: "L1", level: 1, generator_version: 1, status: "draft", image_root: "", questions: [] }).questions).toEqual([]);
  });
});
