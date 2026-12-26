import React from "react";
import type { BridgeWord, PalaceTheme } from "./types";

interface BridgeWordsProps {
  words: BridgeWord[];
  theme: PalaceTheme;
}

export function BridgeWords({ words, theme }: BridgeWordsProps) {
  return (
    <div
      style={{
        background: theme.bgCard,
        border: `1px solid ${theme.border}`,
        borderRadius: 10,
        padding: "0.8rem",
      }}
    >
      <h3
        style={{
          fontFamily: "'Space Grotesk', system-ui, sans-serif",
          fontWeight: 600,
          fontSize: "0.8rem",
          margin: "0 0 0.45rem",
          color: theme.fg,
        }}
      >
        Cross-Station Bridge Words
      </h3>
      <p style={{ fontSize: "0.75rem", color: theme.fgDim, margin: "0 0 0.5rem" }}>
        Words connecting stations across both layers.
      </p>
      <div style={{ display: "flex", flexWrap: "wrap", gap: "0.3rem" }}>
        {words.map((w, i) => (
          <span
            key={i}
            style={{
              display: "inline-flex",
              alignItems: "baseline",
              gap: "0.2rem",
              background: theme.bgPanel,
              border: `1px solid ${theme.border}`,
              borderRadius: 6,
              padding: "0.2rem 0.45rem",
              fontSize: "0.7rem",
            }}
          >
            <span style={{ fontWeight: 600, color: theme.accent }}>{w.bashkir}</span>
            <span style={{ color: theme.fgDim }}>
              ({w.transliteration}) {w.english}
            </span>
            <span style={{ color: theme.fgMuted, fontSize: "0.62rem" }}>
              &rarr; {w.stations.join(", ")}
            </span>
          </span>
        ))}
      </div>
    </div>
  );
}
