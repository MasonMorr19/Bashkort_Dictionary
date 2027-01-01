# Memory Palace React Components

Reusable React component library for the Ufa Memory Palace — geographic vocabulary stations for Bashkir language learning.

## Quick Start

```tsx
import { MemoryPalace, defaultPalaceData } from "./components/memory-palace";

function App() {
  return <MemoryPalace data={defaultPalaceData} />;
}
```

## Components

### `<MemoryPalace>` — Full palace explorer
The top-level component with tabs, map, cards, and bridge words.

```tsx
<MemoryPalace
  data={defaultPalaceData}
  darkMode={true}
  title="My Palace"
  subtitle="Custom subtitle"
/>
```

**Props:**
| Prop | Type | Default |
|------|------|---------|
| `data` | `PalaceData` | required |
| `theme` | `PalaceTheme` | auto (light/dark) |
| `darkMode` | `boolean` | `false` |
| `title` | `string` | "Memory Palace of Ufa" |
| `subtitle` | `string` | "The Knowledge Bridge..." |
| `hearthLabel` | `string` | "Nested Hearth Architecture..." |
| `tabs` | `{ufa?, river?, bridge?}` | defaults |

### `<StationMap>` — SVG schematic map
Standalone numbered-dot map with click handlers.

```tsx
<StationMap
  stations={data.stations}
  walkOrder={data.walkOrders.ufa_city}
  layer="ufa_city"
  theme={lightTheme}
  onStationClick={(id) => console.log(id)}
/>
```

### `<StationCard>` — Expandable vocabulary card
Single station with vocabulary table, mnemonic scene, peg system info.

```tsx
<StationCard
  station={station}
  index={1}
  layer="ufa_city"
  theme={lightTheme}
  defaultOpen={true}
/>
```

### `<BridgeWords>` — Cross-station connections
Shows words that appear in multiple stations.

```tsx
<BridgeWords words={data.bridgeWords} theme={lightTheme} />
```

## Theming

Import `lightTheme` and `darkTheme`, or create your own `PalaceTheme`:

```tsx
import { lightTheme, darkTheme } from "./components/memory-palace";

const customTheme: PalaceTheme = {
  ...lightTheme,
  accent: "#8b5cf6",    // purple accent
  accentLight: "#ede9fe",
};
```

## Data Structure

Supply your own `PalaceData` to use different stations:

```tsx
const myPalace: PalaceData = {
  stations: [
    {
      id: "my_station",
      name: "My Place",
      localName: "Минең урын",
      address: "123 Main St",
      lat: 54.72,
      lng: 55.94,
      theme: "custom",
      layer: "ufa_city",
      vocabulary: [
        {
          bashkir: "һүҙ",
          transliteration: "hüź",
          russian: "слово",
          english: "word",
          mnemonic: "My hook",
          verified: true,
        },
      ],
    },
  ],
  bridgeWords: [],
  walkOrders: { ufa_city: ["my_station"], belaya_river: [] },
};
```

## Using Individual Components in Other Apps

Each component is self-contained and accepts a `PalaceTheme` for styling. You can use `StationMap` alone as a geographic plotter, `StationCard` as a vocabulary flashcard, or `BridgeWords` as a cross-reference panel.

The design tokens (colors, fonts, spacing) match the Space Grotesk + Inter font pairing used across the Knowledge Bridge project.


## Data snapshot and review boundary

This snapshot has 18 stations, 204 station-vocabulary rows (160 existing source-tagged `verified`, 44 explicitly needing review), and nine cross-station bridge words linked only to stations that actually contain the word. Existing verification tags are inherited from project data; they are not evidence of a new fluent-speaker review. New Python entries or imports without an explicit verification flag remain unverified.

The following additional study links are proposed, not present vocabulary records: ҡош at Archaeology Museum; ер at Lala Tulpan Mosque; тел at Congress Hall; халыҡ at Ufa Arena; бал at National Museum. Add the actual source-reviewed vocabulary to each station before listing these as active bridge words. In particular, тел and бал currently occur at only one station each.
