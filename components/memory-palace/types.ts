export interface VocabularyWord {
  bashkir: string;
  transliteration: string;
  russian: string;
  english: string;
  mnemonic: string;
  verified: boolean;
}

export interface Sentence {
  bashkir: string;
  english: string;
  phonetic?: string;
  pattern?: string;
  grammarNote?: string;
}

export interface Proverb {
  bashkir: string;
  english: string;
  russian?: string;
  phonetic?: string;
  theme?: string;
}

export interface Station {
  id: string;
  name: string;
  localName: string;
  address: string;
  lat: number;
  lng: number;
  theme: string;
  layer: "ufa_city" | "belaya_river";
  scene?: string;
  vocabulary: VocabularyWord[];
  sentences?: Sentence[];
  proverbs?: Proverb[];
  parentId?: string;
  peg?: string;
  pegWord?: string;
  km?: number;
  isHearth?: boolean;
  memoryImage?: string;
  soundBridge?: string;
}

export interface BridgeWord {
  bashkir: string;
  transliteration: string;
  english: string;
  stations: string[];
}

export interface PalaceData {
  stations: Station[];
  bridgeWords: BridgeWord[];
  walkOrders: {
    ufa_city: string[];
    belaya_river: string[];
  };
}

export interface PalaceTheme {
  bg: string;
  bgCard: string;
  bgPanel: string;
  fg: string;
  fgDim: string;
  fgMuted: string;
  accent: string;
  accentLight: string;
  river: string;
  riverLight: string;
  gold: string;
  goldLight: string;
  danger: string;
  dangerLight: string;
  border: string;
}

export const lightTheme: PalaceTheme = {
  bg: "#fafaf8",
  bgCard: "#ffffff",
  bgPanel: "#f5f4f0",
  fg: "#1a1a18",
  fgDim: "#6b6960",
  fgMuted: "#9a9588",
  accent: "#2d6a4f",
  accentLight: "#d8f3dc",
  river: "#3a86a8",
  riverLight: "#d4eaf3",
  gold: "#c17f24",
  goldLight: "#fdf0d5",
  danger: "#c44536",
  dangerLight: "#fce4e1",
  border: "#e8e6e0",
};

export const darkTheme: PalaceTheme = {
  bg: "#141413",
  bgCard: "#1e1e1c",
  bgPanel: "#1a1a18",
  fg: "#e8e6e0",
  fgDim: "#9a9588",
  fgMuted: "#6b6960",
  accent: "#52b788",
  accentLight: "#1a3a2a",
  river: "#5daed0",
  riverLight: "#1a2e3a",
  gold: "#e0a040",
  goldLight: "#3a2e1a",
  danger: "#e07060",
  dangerLight: "#3a1a18",
  border: "#2e2e2a",
};
