import React, { useState } from "react";
import type { Station, PalaceTheme } from "./types";

interface StationCardProps {
  station: Station;
  index: number;
  layer: "ufa_city" | "belaya_river";
  theme: PalaceTheme;
  isHighlighted?: boolean;
  defaultOpen?: boolean;
}

export function StationCard({
  station,
  index,
  layer,
  theme,
  isHighlighted = false,
  defaultOpen = false,
}: StationCardProps) {
  const [open, setOpen] = useState(defaultOpen);
  const isRiver = layer === "belaya_river";
  const isSub = !!station.parentId;
  const numColor = station.isHearth ? theme.gold : isRiver ? theme.river : theme.accent;
  const label = isRiver ? station.pegWord || String(index) : isSub ? "\u00b7" : String(index);

  return (
    <div
      style={{
        background: theme.bgCard,
        border: `1px solid ${isHighlighted ? theme.accent : theme.border}`,
        borderRadius: 10,
        overflow: "hidden",
        marginLeft: isSub ? "1.25rem" : 0,
        borderLeft: isSub ? `3px solid ${theme.accentLight}` : undefined,
        boxShadow: isHighlighted ? `0 0 0 1px ${theme.accent}` : undefined,
        transition: "border-color .15s",
      }}
    >
      {/* Header */}
      <div
        onClick={() => setOpen(!open)}
        style={{
          display: "flex",
          alignItems: "flex-start",
          gap: "0.6rem",
          padding: "0.7rem 0.8rem",
          cursor: "pointer",
          userSelect: "none",
        }}
      >
        <div
          style={{
            fontFamily: "'Space Grotesk', system-ui, sans-serif",
            fontWeight: 700,
            fontSize: "0.6rem",
            color: theme.bgCard,
            background: numColor,
            minWidth: "1.4rem",
            height: "1.4rem",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            borderRadius: "50%",
            flexShrink: 0,
          }}
        >
          {label}
        </div>
        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{ fontFamily: "'Space Grotesk', system-ui, sans-serif", fontWeight: 600, fontSize: "0.88rem", margin: 0, color: theme.fg }}>
            {station.name}
          </div>
          <div style={{ fontSize: "0.75rem", color: theme.fgDim, marginTop: "0.03rem" }}>
            {station.localName}
          </div>
          <div style={{ display: "flex", gap: "0.35rem", flexWrap: "wrap", marginTop: "0.25rem" }}>
            <Badge label={station.theme.replace(/_/g, " ")} bg={theme.accentLight} fg={theme.accent} />
            {station.peg && <Badge label={station.pegWord!} bg={theme.riverLight} fg={theme.river} />}
            <Badge label={`${station.vocabulary.length} words`} bg={theme.goldLight} fg={theme.gold} />
          </div>
        </div>
        <span style={{ color: theme.fgMuted, transform: open ? "rotate(90deg)" : "none", transition: "transform .2s", flexShrink: 0, marginTop: "0.2rem", fontSize: "0.7rem" }}>
          &#x25B8;
        </span>
      </div>

      {/* Body */}
      {open && (
        <div style={{ padding: "0 0.8rem 0.8rem", borderTop: `1px solid ${theme.border}` }}>
          {station.peg && (
            <div style={{ background: theme.riverLight, borderRadius: 6, padding: "0.45rem 0.6rem", margin: "0.5rem 0", fontSize: "0.75rem" }}>
              <strong style={{ color: theme.river }}>{station.peg}</strong> = {station.pegWord} &middot; {station.km} km
              {station.isHearth && <strong style={{ color: theme.gold }}> &middot; THE HEARTH</strong>}
            </div>
          )}
          {station.memoryImage && (
            <div style={{ fontSize: "0.78rem", color: theme.fgDim, fontStyle: "italic", padding: "0.5rem 0", lineHeight: 1.55 }}>
              &ldquo;{station.memoryImage}&rdquo;
            </div>
          )}
          {station.soundBridge && (
            <p style={{ fontSize: "0.72rem", color: theme.river, fontFamily: "'Space Grotesk', system-ui, sans-serif", margin: "0.25rem 0 0.4rem" }}>
              <strong style={{ fontWeight: 600 }}>Sound:</strong> {station.soundBridge}
            </p>
          )}
          {station.scene && (
            <div style={{ fontSize: "0.78rem", color: theme.fgDim, fontStyle: "italic", padding: "0.5rem 0" }}>
              {station.scene}
            </div>
          )}
          <VocabTable words={station.vocabulary} theme={theme} />
        </div>
      )}
    </div>
  );
}

function Badge({ label, bg, fg }: { label: string; bg: string; fg: string }) {
  return (
    <span
      style={{
        fontSize: "0.58rem",
        fontWeight: 500,
        letterSpacing: "0.04em",
        padding: "0.1em 0.4em",
        borderRadius: 100,
        textTransform: "uppercase",
        background: bg,
        color: fg,
      }}
    >
      {label}
    </span>
  );
}

function VocabTable({ words, theme }: { words: Station["vocabulary"]; theme: PalaceTheme }) {
  if (!words.length) {
    return <p style={{ color: theme.fgMuted, fontSize: "0.75rem", fontStyle: "italic" }}>(no vocabulary yet)</p>;
  }
  return (
    <div style={{ overflowX: "auto", minWidth: 0 }}>
      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.72rem" }}>
        <thead>
          <tr>
            {["Bashkir", "Phonetic", "Russian", "English", "Mnemonic"].map((h) => (
              <th
                key={h}
                style={{
                  textAlign: "left",
                  fontFamily: "'Space Grotesk', system-ui, sans-serif",
                  fontWeight: 600,
                  fontSize: "0.58rem",
                  textTransform: "uppercase",
                  letterSpacing: "0.06em",
                  color: theme.fgMuted,
                  padding: "0.3rem 0.35rem",
                  borderBottom: `2px solid ${theme.border}`,
                }}
              >
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {words.map((w, i) => (
            <tr key={i}>
              <td style={{ padding: "0.3rem 0.35rem", borderBottom: `1px solid ${theme.border}`, fontWeight: 600, color: theme.accent, whiteSpace: "nowrap" }}>
                {w.bashkir}
                {!w.verified && (
                  <span style={{ display: "inline-block", fontSize: "0.52rem", color: theme.danger, background: theme.dangerLight, padding: "0.08em 0.28em", borderRadius: 3, verticalAlign: "middle", marginLeft: "0.2em", fontWeight: 600 }}>
                    ?
                  </span>
                )}
              </td>
              <td style={{ padding: "0.3rem 0.35rem", borderBottom: `1px solid ${theme.border}`, color: theme.fgDim, fontStyle: "italic" }}>{w.transliteration}</td>
              <td style={{ padding: "0.3rem 0.35rem", borderBottom: `1px solid ${theme.border}`, color: theme.fg }}>{w.russian}</td>
              <td style={{ padding: "0.3rem 0.35rem", borderBottom: `1px solid ${theme.border}`, color: theme.fg }}>{w.english}</td>
              <td style={{ padding: "0.3rem 0.35rem", borderBottom: `1px solid ${theme.border}`, fontSize: "0.65rem", color: theme.fgMuted }}>{w.mnemonic}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
