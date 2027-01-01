import React, { useState, useCallback, useRef, useEffect, useMemo } from "react";
import type { PalaceData, PalaceTheme } from "./types";
import { lightTheme, darkTheme } from "./types";
import { StationMap } from "./StationMap";
import { StationCard } from "./StationCard";
import { BridgeWords } from "./BridgeWords";

type Layer = "ufa_city" | "belaya_river" | "bridge";

interface MemoryPalaceProps {
  data: PalaceData;
  theme?: PalaceTheme;
  darkMode?: boolean;
  title?: string;
  subtitle?: string;
  hearthLabel?: string;
  tabs?: { ufa?: string; river?: string; bridge?: string };
}

export function MemoryPalace({
  data,
  theme: userTheme,
  darkMode = false,
  title = "Memory Palace of Ufa",
  subtitle = "The Knowledge Bridge: Bashkortostan \u2194 America",
  hearthLabel = "Nested Hearth Architecture \u00b7 Ufa Layer",
  tabs = {},
}: MemoryPalaceProps) {
  const [activeLayer, setActiveLayer] = useState<Layer>("ufa_city");
  const [highlightedStation, setHighlightedStation] = useState<string | null>(null);
  const cardRefs = useRef<Record<string, HTMLDivElement | null>>({});

  const theme = userTheme || (darkMode ? darkTheme : lightTheme);

  const tabLabels = {
    ufa: tabs.ufa || "Ufa City Walk",
    river: tabs.river || "Belaya River",
    bridge: tabs.bridge || "Bridge Words",
  };

  const stats = useMemo(() => {
    const totalWords = data.stations.reduce((a, s) => a + s.vocabulary.length, 0);
    const unverified = data.stations.reduce((a, s) => a + s.vocabulary.filter((w) => !w.verified).length, 0);
    return {
      stations: data.stations.length,
      words: totalWords,
      verified: totalWords - unverified,
      review: unverified,
      bridge: data.bridgeWords.length,
    };
  }, [data]);

  const handleStationClick = useCallback((id: string) => {
    setHighlightedStation(id);
    const el = cardRefs.current[id];
    if (el) el.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }, []);

  const walkOrder = activeLayer === "belaya_river" ? data.walkOrders.belaya_river : data.walkOrders.ufa_city;

  const orderedStations = useMemo(
    () =>
      walkOrder
        .map((id) => data.stations.find((s) => s.id === id))
        .filter(Boolean) as typeof data.stations,
    [data.stations, walkOrder]
  );

  let mainIdx = 0;

  return (
    <div style={{ fontFamily: "'Inter', system-ui, sans-serif", color: theme.fg, lineHeight: 1.55 }}>
      {/* Header */}
      <div style={{ textAlign: "center", padding: "1.5rem 0 0.5rem" }}>
        <h1 style={{ fontFamily: "'Space Grotesk', system-ui, sans-serif", fontSize: "1.5rem", fontWeight: 600, letterSpacing: "-0.02em", margin: 0 }}>
          {title}
        </h1>
        <div style={{ fontSize: "0.82rem", color: theme.fgDim, marginTop: "0.2rem" }}>{subtitle}</div>
        <span
          style={{
            display: "inline-block",
            fontSize: "0.63rem",
            fontFamily: "'Space Grotesk', system-ui, sans-serif",
            fontWeight: 500,
            letterSpacing: "0.08em",
            textTransform: "uppercase",
            color: theme.gold,
            background: theme.goldLight,
            padding: "0.2em 0.65em",
            borderRadius: 100,
            marginTop: "0.4rem",
          }}
        >
          {hearthLabel}
        </span>
      </div>

      {/* Stats */}
      <div style={{ display: "flex", gap: "0.4rem", justifyContent: "center", flexWrap: "wrap", padding: "0.5rem 0 0.8rem" }}>
        {Object.entries(stats).map(([label, value]) => (
          <div
            key={label}
            style={{
              background: theme.bgCard,
              border: `1px solid ${theme.border}`,
              borderRadius: 6,
              padding: "0.35rem 0.65rem",
              textAlign: "center",
            }}
          >
            <div style={{ fontFamily: "'Space Grotesk', system-ui, sans-serif", fontWeight: 700, fontSize: "1.15rem", color: theme.accent }}>
              {value}
            </div>
            <div style={{ fontSize: "0.58rem", textTransform: "uppercase", letterSpacing: "0.06em", color: theme.fgDim }}>
              {label}
            </div>
          </div>
        ))}
      </div>

      {/* Tabs */}
      <div
        style={{
          display: "flex",
          gap: 2,
          background: theme.border,
          borderRadius: 10,
          padding: 2,
          marginBottom: "0.75rem",
        }}
      >
        {(["ufa_city", "belaya_river", "bridge"] as Layer[]).map((l) => {
          const label = l === "ufa_city" ? tabLabels.ufa : l === "belaya_river" ? tabLabels.river : tabLabels.bridge;
          const isActive = activeLayer === l;
          return (
            <button
              key={l}
              onClick={() => { setActiveLayer(l); setHighlightedStation(null); }}
              style={{
                flex: 1,
                textAlign: "center",
                padding: "0.5rem 0.3rem",
                fontFamily: "'Space Grotesk', system-ui, sans-serif",
                fontSize: "0.72rem",
                fontWeight: 500,
                color: isActive ? theme.fg : theme.fgDim,
                background: isActive ? theme.bgCard : "transparent",
                border: "none",
                borderRadius: 8,
                cursor: "pointer",
                boxShadow: isActive ? "0 1px 3px rgba(0,0,0,.08)" : undefined,
                transition: "background .15s, color .15s",
              }}
            >
              {label}
            </button>
          );
        })}
      </div>

      {/* Map */}
      {activeLayer !== "bridge" && (
        <div
          style={{
            borderRadius: 10,
            border: `1px solid ${theme.border}`,
            background: theme.bgCard,
            overflow: "hidden",
            marginBottom: "0.75rem",
          }}
        >
          <StationMap
            stations={data.stations}
            walkOrder={walkOrder}
            layer={activeLayer as "ufa_city" | "belaya_river"}
            theme={theme}
            onStationClick={handleStationClick}
          />
          {/* Legend */}
          <div
            style={{
              display: "flex",
              flexWrap: "wrap",
              gap: "0.3rem 0.6rem",
              padding: "0.5rem 0.75rem",
              borderTop: `1px solid ${theme.border}`,
              fontSize: "0.65rem",
              color: theme.fgDim,
            }}
          >
            {(() => {
              let idx = 0;
              return orderedStations
                .filter((s) => !s.parentId)
                .map((s) => {
                  idx++;
                  const isRiver = activeLayer === "belaya_river";
                  const col = s.isHearth ? theme.gold : isRiver ? theme.river : theme.accent;
                  const label = isRiver ? s.pegWord || String(idx) : String(idx);
                  return (
                    <span
                      key={s.id}
                      onClick={() => handleStationClick(s.id)}
                      style={{ display: "flex", alignItems: "center", gap: "0.25rem", cursor: "pointer" }}
                    >
                      <span
                        style={{
                          fontFamily: "'Space Grotesk', system-ui, sans-serif",
                          fontWeight: 700,
                          fontSize: "0.55rem",
                          color: theme.bgCard,
                          background: col,
                          width: "1.1rem",
                          height: "1.1rem",
                          display: "inline-flex",
                          alignItems: "center",
                          justifyContent: "center",
                          borderRadius: "50%",
                          flexShrink: 0,
                        }}
                      >
                        {label}
                      </span>
                      {s.name}
                    </span>
                  );
                });
            })()}
          </div>
        </div>
      )}

      {/* Content */}
      {activeLayer === "bridge" ? (
        <BridgeWords words={data.bridgeWords} theme={theme} />
      ) : (
        <div style={{ display: "flex", flexDirection: "column", gap: "0.6rem", paddingBottom: "2rem" }}>
          {orderedStations.map((s) => {
            if (!s.parentId) mainIdx++;
            return (
              <div key={s.id} ref={(el) => { cardRefs.current[s.id] = el; }}>
                <StationCard
                  station={s}
                  index={mainIdx}
                  layer={activeLayer as "ufa_city" | "belaya_river"}
                  theme={theme}
                  isHighlighted={highlightedStation === s.id}
                />
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
