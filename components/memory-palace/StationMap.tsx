import React, { useMemo, useCallback, useState } from "react";
import type { Station, PalaceTheme } from "./types";

interface StationMapProps {
  stations: Station[];
  walkOrder: string[];
  layer: "ufa_city" | "belaya_river";
  theme: PalaceTheme;
  onStationClick?: (stationId: string) => void;
  width?: number;
  height?: number;
}

export function StationMap({
  stations,
  walkOrder,
  layer,
  theme,
  onStationClick,
  width = 600,
  height = 320,
}: StationMapProps) {
  const [hoveredId, setHoveredId] = useState<string | null>(null);

  const ordered = useMemo(
    () => walkOrder.map((id) => stations.find((s) => s.id === id)).filter(Boolean) as Station[],
    [stations, walkOrder]
  );

  const mainStations = useMemo(() => ordered.filter((s) => !s.parentId), [ordered]);
  const isRiver = layer === "belaya_river";

  const { project, bounds } = useMemo(() => {
    const lats = mainStations.map((s) => s.lat);
    const lngs = mainStations.map((s) => s.lng);
    const minLa = Math.min(...lats),
      maxLa = Math.max(...lats);
    const minLn = Math.min(...lngs),
      maxLn = Math.max(...lngs);
    const pLa = (maxLa - minLa) * 0.2 || 0.01;
    const pLn = (maxLn - minLn) * 0.2 || 0.01;
    const b = { minLa: minLa - pLa, maxLa: maxLa + pLa, minLn: minLn - pLn, maxLn: maxLn + pLn };
    return {
      project: (la: number, ln: number): [number, number] => [
        ((ln - b.minLn) / (b.maxLn - b.minLn)) * width,
        (1 - (la - b.minLa) / (b.maxLa - b.minLa)) * height,
      ],
      bounds: b,
    };
  }, [mainStations, width, height]);

  const handleClick = useCallback(
    (id: string) => {
      onStationClick?.(id);
    },
    [onStationClick]
  );

  let mainIdx = 0;

  return (
    <svg viewBox={`0 0 ${width} ${height}`} style={{ width: "100%", height: "auto" }}>
      {/* Grid */}
      {[1, 2, 3, 4, 5].map((i) => (
        <line
          key={i}
          x1={0}
          y1={(height * i) / 6}
          x2={width}
          y2={(height * i) / 6}
          stroke={theme.border}
          strokeWidth={0.5}
          strokeDasharray="4,4"
        />
      ))}

      {/* Route line */}
      {(() => {
        const pts = mainStations.map((s) => project(s.lat, s.lng));
        const d = pts.reduce(
          (acc, [x, y], i) => (i === 0 ? `M${x},${y}` : `${acc} L${x},${y}`),
          ""
        );
        return (
          <path
            d={d}
            fill="none"
            stroke={isRiver ? theme.river : theme.accent}
            strokeWidth={isRiver ? 3 : 1.5}
            strokeOpacity={isRiver ? 0.25 : 0.2}
            strokeDasharray={isRiver ? undefined : "6,4"}
            strokeLinecap="round"
          />
        );
      })()}

      {/* Station dots */}
      {ordered.map((s) => {
        const [x, y] = project(s.lat, s.lng);
        const isSub = !!s.parentId;
        const col = s.isHearth ? theme.gold : isRiver ? theme.river : theme.accent;
        const isHov = hoveredId === s.id;

        if (isSub) {
          return (
            <circle
              key={s.id}
              cx={x}
              cy={y}
              r={isHov ? 7 : 4}
              fill={col}
              fillOpacity={0.6}
              stroke={theme.bgCard}
              strokeWidth={1}
              style={{ cursor: "pointer", transition: "r .15s" }}
              onClick={() => handleClick(s.id)}
              onMouseEnter={() => setHoveredId(s.id)}
              onMouseLeave={() => setHoveredId(null)}
            />
          );
        }

        mainIdx++;
        const label = isRiver ? (s.pegWord || String(mainIdx)) : String(mainIdx);

        return (
          <g key={s.id} onClick={() => handleClick(s.id)} style={{ cursor: "pointer" }}>
            <circle
              cx={x}
              cy={y}
              r={isHov ? 10 : 8}
              fill={col}
              stroke={theme.bgCard}
              strokeWidth={2}
              style={{ transition: "r .15s" }}
              onMouseEnter={() => setHoveredId(s.id)}
              onMouseLeave={() => setHoveredId(null)}
            />
            <text
              x={x}
              y={y + (isRiver ? 3 : 3.5)}
              textAnchor="middle"
              fill={theme.bgCard}
              fontSize={isRiver ? 6 : 8}
              fontWeight={700}
              fontFamily="'Space Grotesk', system-ui, sans-serif"
              pointerEvents="none"
            >
              {label}
            </text>
          </g>
        );
      })}

      {/* Hover tooltip */}
      {hoveredId && (() => {
        const s = ordered.find((st) => st.id === hoveredId);
        if (!s) return null;
        const [x, y] = project(s.lat, s.lng);
        return (
          <g pointerEvents="none">
            <rect
              x={x - 60}
              y={y - 26}
              width={120}
              height={18}
              rx={4}
              fill={theme.fg}
              opacity={0.9}
            />
            <text
              x={x}
              y={y - 14}
              textAnchor="middle"
              fill={theme.bg}
              fontSize={8}
              fontFamily="'Space Grotesk', system-ui, sans-serif"
              fontWeight={500}
            >
              {s.name}
            </text>
          </g>
        );
      })()}
    </svg>
  );
}
