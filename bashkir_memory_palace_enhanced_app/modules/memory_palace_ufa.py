"""
Memory Palace — Ufa Layer (Nested Hearth Architecture)
=======================================================
Geographic memory palace mapping physical locations in Ufa and along the
Belaya (Agidel) River to vocabulary stations for language learning.

Architecture:
    Bizhbulyak (personal anchor) → **Ufa (cultural hearth)** → Universal (anthropological layer)

Two complementary layers:
    1. **Ufa City Walk** — 12 micro-stations at real Ufa landmarks
    2. **Belaya River Journey** — 6 macro-stations along the 1,430 km river
       using the Lorayne Major/Peg mnemonic system

Each physical location becomes a locus in the memory palace where Bashkir
vocabulary is stored. The whole structure exports to Knight Lab StoryMapJS
and ArcGIS GeoJSON for the anthropological StoryMap project
"The Knowledge Bridge: Bashkortostan ↔ America."

Sources:
    - ufa-memory-palace-prompts.md  (vocabulary lists, mnemonic scenes)
    - ufa_memory_palace.html        (Belaya River journey, peg system)
    - bashkir-america-storymap.html (thematic layers, person nodes)
"""

import csv
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple


VALID_THEMES = {
    "mythology", "commerce", "food", "historic_trade", "performance",
    "hockey", "hero_identity", "language_history", "artifacts",
    "sacred_islam", "history_colonialism", "politics",
    "source", "industry", "geology", "hearth", "nature", "confluence",
}


# ── Data models ─────────────────────────────────────────────────────────────

@dataclass
class Sentence:
    """A Bashkir example sentence tied to a memory palace station."""
    bashkir: str
    english: str
    phonetic: str = ""
    pattern: str = ""
    grammar_note: str = ""

    def to_dict(self) -> Dict:
        return {
            "bashkir": self.bashkir,
            "english": self.english,
            "phonetic": self.phonetic,
            "pattern": self.pattern,
            "grammar_note": self.grammar_note,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "Sentence":
        return cls(
            bashkir=data["bashkir"],
            english=data["english"],
            phonetic=data.get("phonetic", ""),
            pattern=data.get("pattern", ""),
            grammar_note=data.get("grammar_note", ""),
        )


@dataclass
class Proverb:
    """A Bashkir proverb (мәҡәл) tied to a memory palace station."""
    bashkir: str
    english: str
    russian: str = ""
    phonetic: str = ""
    theme: str = ""

    def to_dict(self) -> Dict:
        return {
            "bashkir": self.bashkir,
            "english": self.english,
            "russian": self.russian,
            "phonetic": self.phonetic,
            "theme": self.theme,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "Proverb":
        return cls(
            bashkir=data["bashkir"],
            english=data["english"],
            russian=data.get("russian", ""),
            phonetic=data.get("phonetic", ""),
            theme=data.get("theme", ""),
        )


@dataclass
class VocabularyWord:
    """A Bashkir vocabulary word attached to a memory palace station."""
    bashkir: str
    transliteration: str = ""
    russian: str = ""
    english: str = ""
    mnemonic: str = ""
    verified: bool = True
    peg_anchor: str = ""

    def to_dict(self) -> Dict:
        d: Dict = {
            "bashkir": self.bashkir,
            "transliteration": self.transliteration,
            "russian": self.russian,
            "english": self.english,
            "mnemonic": self.mnemonic,
            "verified": self.verified,
        }
        if self.peg_anchor:
            d["peg_anchor"] = self.peg_anchor
        return d

    @classmethod
    def from_dict(cls, data: Dict) -> "VocabularyWord":
        return cls(
            bashkir=data["bashkir"],
            transliteration=data.get("transliteration", ""),
            russian=data.get("russian", ""),
            english=data.get("english", ""),
            mnemonic=data.get("mnemonic", ""),
            verified=data.get("verified", True),
            peg_anchor=data.get("peg_anchor", ""),
        )


@dataclass
class KnightLabSlide:
    """Metadata formatted for Knight Lab StoryMapJS export."""
    title: str
    text: str
    media_url: str = ""
    media_caption: str = ""
    location_lat: float = 0.0
    location_lon: float = 0.0
    zoom: int = 15

    def to_dict(self) -> Dict:
        slide: Dict = {
            "text": {
                "headline": self.title,
                "text": self.text,
            },
            "location": {
                "lat": self.location_lat,
                "lon": self.location_lon,
                "zoom": self.zoom,
            },
        }
        if self.media_url:
            slide["media"] = {
                "url": self.media_url,
                "caption": self.media_caption,
            }
        return slide


@dataclass
class HearthConnection:
    """Link between a Belaya River station and the Ufa hearth."""
    from_id: str
    to_id: str
    label: str
    connection_type: str

    def to_dict(self) -> Dict:
        return {
            "from": self.from_id,
            "to": self.to_id,
            "label": self.label,
            "type": self.connection_type,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "HearthConnection":
        return cls(
            from_id=data["from"],
            to_id=data["to"],
            label=data["label"],
            connection_type=data["type"],
        )


@dataclass
class Station:
    """A memory palace station — a real place in Ufa or along the Belaya River.

    Ufa city stations have addresses and parent/child relationships.
    Belaya River stations have peg system fields for the Lorayne method.
    """
    id: str
    name_en: str
    name_local: str
    address: str
    lat: float
    lng: float
    theme: str
    mnemonic_note: str = ""
    mnemonic_scene: str = ""
    parent_station_id: Optional[str] = None
    vocabulary_words: List[VocabularyWord] = field(default_factory=list)
    sentences: List[Sentence] = field(default_factory=list)
    proverbs: List[Proverb] = field(default_factory=list)
    knightlab_slide: Optional[KnightLabSlide] = None
    zoom_level: int = 15
    name_ru: str = ""
    # Belaya River journey fields
    layer: str = "ufa_city"
    peg_num: str = ""
    peg_word: str = ""
    km_from_source: int = 0
    memory_image: str = ""
    sound_bridge: str = ""
    storymap_media: str = ""
    is_hearth: bool = False
    hearth_type: str = ""

    def __post_init__(self) -> None:
        if self.knightlab_slide is None:
            self.knightlab_slide = KnightLabSlide(
                title=self.name_en,
                text=self._build_slide_text(),
                media_url=self.storymap_media,
                media_caption=self.name_local,
                location_lat=self.lat,
                location_lon=self.lng,
                zoom=self.zoom_level,
            )

    def _build_slide_text(self) -> str:
        parts = [f"<b>{self.name_local}</b>"]
        if self.name_ru and self.name_ru != self.name_local:
            parts.append(f" / {self.name_ru}")
        if self.address:
            parts.append(f"<br>{self.address}")
        if self.peg_num:
            parts.append(f"<br><em>{self.peg_num} — {self.peg_word}</em>")
        if self.mnemonic_note:
            parts.append(f"<p><em>{self.mnemonic_note}</em></p>")
        if self.memory_image:
            parts.append(f'<p><em>"{self.memory_image}"</em></p>')
        if self.sound_bridge:
            parts.append(f"<p><strong>Sound Bridge:</strong> {self.sound_bridge}</p>")
        if self.vocabulary_words:
            rows = "".join(
                f"<tr><td>{w.bashkir}</td><td>{w.transliteration}</td>"
                f"<td>{w.english}</td></tr>"
                for w in self.vocabulary_words
            )
            parts.append(
                f"<table><tr><th>Bashkir</th><th>Phonetic</th>"
                f"<th>English</th></tr>{rows}</table>"
            )
        return "".join(parts)

    def to_dict(self) -> Dict:
        d: Dict = {
            "id": self.id,
            "name_en": self.name_en,
            "name_local": self.name_local,
            "name_ru": self.name_ru,
            "address": self.address,
            "lat": self.lat,
            "lng": self.lng,
            "theme": self.theme,
            "layer": self.layer,
            "zoom_level": self.zoom_level,
            "mnemonic_note": self.mnemonic_note,
            "mnemonic_scene": self.mnemonic_scene,
            "parent_station_id": self.parent_station_id,
            "vocabulary_words": [w.to_dict() for w in self.vocabulary_words],
            "sentences": [s.to_dict() for s in self.sentences],
            "proverbs": [p.to_dict() for p in self.proverbs],
            "knightlab_slide": self.knightlab_slide.to_dict() if self.knightlab_slide else None,
        }
        if self.layer == "belaya_river":
            d.update({
                "peg_num": self.peg_num,
                "peg_word": self.peg_word,
                "km_from_source": self.km_from_source,
                "memory_image": self.memory_image,
                "sound_bridge": self.sound_bridge,
                "storymap_media": self.storymap_media,
                "is_hearth": self.is_hearth,
                "hearth_type": self.hearth_type,
            })
        return d

    @classmethod
    def from_dict(cls, data: Dict) -> "Station":
        vocab = [VocabularyWord.from_dict(w) for w in data.get("vocabulary_words", [])]
        sents = [Sentence.from_dict(s) for s in data.get("sentences", [])]
        provs = [Proverb.from_dict(p) for p in data.get("proverbs", [])]
        kl = data.get("knightlab_slide")
        knightlab = None
        if kl:
            knightlab = KnightLabSlide(
                title=kl["text"]["headline"],
                text=kl["text"]["text"],
                media_url=kl.get("media", {}).get("url", ""),
                media_caption=kl.get("media", {}).get("caption", ""),
                location_lat=kl["location"]["lat"],
                location_lon=kl["location"]["lon"],
                zoom=kl["location"].get("zoom", 15),
            )
        return cls(
            id=data["id"],
            name_en=data["name_en"],
            name_local=data["name_local"],
            name_ru=data.get("name_ru", ""),
            address=data.get("address", ""),
            lat=data["lat"],
            lng=data["lng"],
            theme=data["theme"],
            layer=data.get("layer", "ufa_city"),
            zoom_level=data.get("zoom_level", 15),
            mnemonic_note=data.get("mnemonic_note", ""),
            mnemonic_scene=data.get("mnemonic_scene", ""),
            parent_station_id=data.get("parent_station_id"),
            vocabulary_words=vocab,
            sentences=sents,
            proverbs=provs,
            knightlab_slide=knightlab,
            peg_num=data.get("peg_num", ""),
            peg_word=data.get("peg_word", ""),
            km_from_source=data.get("km_from_source", 0),
            memory_image=data.get("memory_image", ""),
            sound_bridge=data.get("sound_bridge", ""),
            storymap_media=data.get("storymap_media", ""),
            is_hearth=data.get("is_hearth", False),
            hearth_type=data.get("hearth_type", ""),
        )


# ── Cross-station bridge words ──────────────────────────────────────────────

CROSS_STATION_WORDS: List[Dict] = [
    {"bashkir": "ҡош", "transliteration": "qoş", "english": "bird",
     "stations": ["seven_girls_fountain", "ufa_arena", "museum_archaeology"]},
    {"bashkir": "батыр", "transliteration": "batır", "english": "hero",
     "stations": ["seven_girls_fountain", "ufa_arena", "salavat_yulaev_monument"]},
    {"bashkir": "ер", "transliteration": "yer", "english": "earth/land",
     "stations": ["salavat_yulaev_monument", "lala_tulpan_mosque", "belaya_sterlitamak"]},
    {"bashkir": "тел", "transliteration": "tel", "english": "language",
     "stations": ["national_museum", "congress_hall"]},
    {"bashkir": "һүҙ", "transliteration": "hüź", "english": "word",
     "stations": ["national_museum", "congress_hall"]},
    {"bashkir": "ирек", "transliteration": "irek", "english": "freedom",
     "stations": ["seven_girls_fountain", "salavat_yulaev_monument", "belaya_kama"]},
    {"bashkir": "халыҡ", "transliteration": "xalıq", "english": "people/nation",
     "stations": ["salavat_yulaev_monument", "ufa_arena", "belaya_sterlitamak"]},
    {"bashkir": "дуҫ", "transliteration": "duś", "english": "friend",
     "stations": ["oufa_america", "monument_druzhby"]},
    {"bashkir": "бал", "transliteration": "bal", "english": "honey",
     "stations": ["barakat_restaurant", "national_museum"]},
    {"bashkir": "Ағиҙел", "transliteration": "Ağiźel", "english": "Belaya River",
     "stations": ["salavat_yulaev_monument", "monument_druzhby"]},
    {"bashkir": "тимер", "transliteration": "timer", "english": "iron/steel",
     "stations": ["ufa_arena", "museum_archaeology", "belaya_beloretsk"]},
]


# ── Memory Palace ───────────────────────────────────────────────────────────

class MemoryPalaceUfa:
    """Geographic memory palace for Ufa and the Belaya River, Bashkortostan.

    Two layers:
        - **ufa_city**: 12 micro-stations at Ufa landmarks
        - **belaya_river**: 6 macro-stations along the 1,430 km river

    Stations can be walked in geographic order, queried by theme, searched
    for vocabulary, and exported to Knight Lab StoryMapJS, ArcGIS GeoJSON,
    or CSV.
    """

    def __init__(
        self,
        stations: Optional[List[Station]] = None,
        hearth_connections: Optional[List[HearthConnection]] = None,
    ) -> None:
        self._stations: Dict[str, Station] = {}
        for s in (stations or []):
            self._stations[s.id] = s
        self._hearth_connections = hearth_connections or []

    # ── Station access ──────────────────────────────────────────────────

    @property
    def stations(self) -> List[Station]:
        return sorted(self._stations.values(), key=lambda s: s.id)

    def get_station(self, station_id: str) -> Optional[Station]:
        return self._stations.get(station_id)

    def get_station_by_name(self, name: str) -> Optional[Station]:
        lower = name.lower()
        for s in self._stations.values():
            if s.name_en.lower() == lower or s.name_local.lower() == lower:
                return s
        return None

    def get_children(self, parent_id: str) -> List[Station]:
        return [s for s in self._stations.values() if s.parent_station_id == parent_id]

    def get_stations_by_theme(self, theme: str) -> List[Station]:
        return [s for s in self._stations.values() if s.theme == theme]

    def get_stations_by_layer(self, layer: str) -> List[Station]:
        return [s for s in self._stations.values() if s.layer == layer]

    # ── Vocabulary management ───────────────────────────────────────────

    def add_vocabulary(
        self,
        station_name: str,
        bashkir_word: str,
        transliteration: str = "",
        russian_word: str = "",
        english_word: str = "",
        mnemonic: str = "",
        verified: bool = True,
    ) -> bool:
        """Attach a new vocabulary word to a station. Returns True on success."""
        station = self.get_station_by_name(station_name)
        if station is None:
            station = self.get_station(station_name)
        if station is None:
            return False
        for w in station.vocabulary_words:
            if w.bashkir == bashkir_word:
                return False
        station.vocabulary_words.append(
            VocabularyWord(
                bashkir=bashkir_word,
                transliteration=transliteration,
                russian=russian_word,
                english=english_word,
                mnemonic=mnemonic,
                verified=verified,
            )
        )
        if station.knightlab_slide:
            station.knightlab_slide.text = station._build_slide_text()
        return True

    def find_word(self, query: str) -> List[Tuple[Station, VocabularyWord]]:
        """Search all stations for a word by Bashkir, English, or transliteration."""
        results: List[Tuple[Station, VocabularyWord]] = []
        lower = query.lower()
        for s in self._stations.values():
            for w in s.vocabulary_words:
                if (w.bashkir.lower() == lower
                        or w.english.lower() == lower
                        or w.transliteration.lower() == lower):
                    results.append((s, w))
        return results

    def get_cross_station_words(self) -> List[Dict]:
        """Return vocabulary that appears in multiple stations."""
        return CROSS_STATION_WORDS

    # ── Statistics ──────────────────────────────────────────────────────

    def palace_stats(self) -> Dict:
        """Return summary statistics for the entire palace."""
        all_stations = list(self._stations.values())
        city = [s for s in all_stations if s.layer == "ufa_city"]
        river = [s for s in all_stations if s.layer == "belaya_river"]
        main = [s for s in city if s.parent_station_id is None]
        subs = [s for s in city if s.parent_station_id is not None]

        total_words = sum(len(s.vocabulary_words) for s in all_stations)
        unverified = sum(
            1 for s in all_stations
            for w in s.vocabulary_words if not w.verified
        )

        theme_counts: Dict[str, int] = {}
        for s in all_stations:
            for _ in s.vocabulary_words:
                theme_counts[s.theme] = theme_counts.get(s.theme, 0) + 1

        stats = {
            "total_stations": len(all_stations),
            "ufa_city_main": len(main),
            "ufa_city_sub": len(subs),
            "belaya_river": len(river),
            "total_vocabulary": total_words,
            "unverified_words": unverified,
            "verified_words": total_words - unverified,
            "words_by_theme": theme_counts,
            "cross_station_words": len(CROSS_STATION_WORDS),
            "hearth_connections": len(self._hearth_connections),
        }
        return stats

    # ── Walking tours ──────────────────────────────────────────────────

    _UFA_WALK_ORDER = [
        "salavat_yulaev_monument",
        "monument_druzhby",
        "congress_hall",
        "seven_girls_fountain",
        "oufa_america",
        "barakat_restaurant",
        "gostiny_dvor",
        "bashkir_opera_ballet",
        "national_museum",
        "museum_archaeology",
        "ufa_arena",
        "lala_tulpan_mosque",
    ]

    _BELAYA_WALK_ORDER = [
        "belaya_iremel",
        "belaya_beloretsk",
        "belaya_sterlitamak",
        "belaya_ufa",
        "belaya_birsk",
        "belaya_kama",
    ]

    def _ordered_stations(self, layer: str = "ufa_city") -> List[Station]:
        order = self._UFA_WALK_ORDER if layer == "ufa_city" else self._BELAYA_WALK_ORDER
        ordered: List[Station] = []
        for sid in order:
            if sid in self._stations:
                ordered.append(self._stations[sid])
        remaining = [
            s for s in self._stations.values()
            if s.layer == layer and s.id not in order
        ]
        remaining.sort(key=lambda s: s.lat)
        ordered.extend(remaining)
        return ordered

    def walk_palace(
        self,
        start_station: Optional[str] = None,
        layer: str = "both",
    ) -> str:
        """Guided walk through the memory palace.

        Args:
            start_station: English name or id to begin from.
            layer: 'ufa_city', 'belaya_river', or 'both'.
        """
        lines: List[str] = []
        lines.append("=" * 72)
        lines.append("  MEMORY PALACE — Nested Hearth Architecture")
        lines.append("  The Knowledge Bridge: Bashkortostan <-> America")
        lines.append("=" * 72)

        if layer in ("ufa_city", "both"):
            lines.append("")
            lines.append("-" * 72)
            lines.append("  LAYER 1: UFA CITY WALK (12 stations, south to north)")
            lines.append("-" * 72)
            lines.extend(self._walk_layer("ufa_city", start_station))

        if layer in ("belaya_river", "both"):
            lines.append("")
            lines.append("-" * 72)
            lines.append("  LAYER 2: BELAYA RIVER JOURNEY (6 stations, 1,430 km)")
            lines.append("  Lorayne Major/Peg System: 1=TIDY 2=NEON 3=MUMMY")
            lines.append("    4=ROWER 5=LILY 6=SHOE")
            lines.append("-" * 72)
            lines.extend(self._walk_layer("belaya_river", start_station))

        # Stats footer
        stats = self.palace_stats()
        lines.append("")
        lines.append("=" * 72)
        lines.append(f"  Stations visited: {stats['total_stations']}  |  "
                      f"Vocabulary: {stats['total_vocabulary']}  |  "
                      f"Unverified: {stats['unverified_words']}")
        lines.append("=" * 72)

        text = "\n".join(lines)
        print(text)
        return text

    def _walk_layer(self, layer: str, start_station: Optional[str]) -> List[str]:
        route = self._ordered_stations(layer)
        if start_station:
            lower = start_station.lower()
            for i, s in enumerate(route):
                if (s.name_en.lower() == lower
                        or s.name_local.lower() == lower
                        or s.id == start_station):
                    route = route[i:] + route[:i]
                    break

        lines: List[str] = []
        for i, station in enumerate(route, 1):
            indent = "    " if station.parent_station_id else ""
            prefix = (f"  -> Sub-station {i}" if station.parent_station_id
                      else f"  Station {i}")

            lines.append("")
            lines.append(f"{indent}{prefix}: {station.name_en}")
            lines.append(f"{indent}  ({station.name_local})")
            lines.append(f"{indent}  Theme: {station.theme}")
            if station.address:
                lines.append(f"{indent}  Address: {station.address}")
            lines.append(f"{indent}  Coords: {station.lat:.4f} N, {station.lng:.4f} E")

            if station.peg_num:
                lines.append(f"{indent}  Peg: {station.peg_num} = {station.peg_word}"
                             f"  |  {station.km_from_source} km from source")
            if station.mnemonic_note:
                lines.append(f"{indent}  Note: {station.mnemonic_note}")
            if station.memory_image:
                lines.append(f'{indent}  Image: "{station.memory_image[:120]}..."')
            if station.sound_bridge:
                lines.append(f"{indent}  Sound: {station.sound_bridge}")
            if station.mnemonic_scene:
                lines.append(f"{indent}  Scene: {station.mnemonic_scene[:200]}")

            if station.vocabulary_words:
                lines.append(f"{indent}  Vocabulary ({len(station.vocabulary_words)} words):")
                for w in station.vocabulary_words:
                    flag = "" if w.verified else " [!unverified]"
                    trans = f" ({w.transliteration})" if w.transliteration else ""
                    ru = f" / {w.russian}" if w.russian else ""
                    eng = f" -- {w.english}" if w.english else ""
                    mn = f'  "{w.mnemonic}"' if w.mnemonic else ""
                    lines.append(f"{indent}    {w.bashkir}{trans}{ru}{eng}{mn}{flag}")
            else:
                lines.append(f"{indent}  (no vocabulary attached yet)")

        return lines

    # ── KnightLab StoryMapJS export ────────────────────────────────────

    def export_to_knightlab_json(
        self,
        filepath: Optional[str] = None,
        layer: str = "both",
    ) -> Dict:
        """Export to Knight Lab StoryMapJS JSON format."""
        overview: Dict = {
            "type": "overview",
            "text": {
                "headline": "<h2>The Knowledge Bridge: Bashkortostan <-> America</h2>",
                "text": (
                    "<p>A geographic memory palace mapping Bashkir vocabulary to "
                    "the physical landscape of Ufa and the Belaya River. Part of "
                    "the Nested Hearth Architecture: Bizhbulyak (personal anchor) "
                    "-> Ufa (cultural hearth) -> Universal (anthropological layer).</p>"
                ),
            },
            "location": {"lat": 54.7350, "lon": 55.9580},
        }

        slides = [overview]

        if layer in ("ufa_city", "both"):
            for station in self._ordered_stations("ufa_city"):
                if station.knightlab_slide:
                    slides.append(station.knightlab_slide.to_dict())

        if layer in ("belaya_river", "both"):
            for station in self._ordered_stations("belaya_river"):
                if station.knightlab_slide:
                    slides.append(station.knightlab_slide.to_dict())

        storymap: Dict = {"storymap": {"slides": slides}}

        if filepath:
            out = Path(filepath)
            out.parent.mkdir(parents=True, exist_ok=True)
            with open(out, "w", encoding="utf-8") as f:
                json.dump(storymap, f, ensure_ascii=False, indent=2)

        return storymap

    # ── ArcGIS GeoJSON export ──────────────────────────────────────────

    def export_to_arcgis_geojson(self, filepath: Optional[str] = None) -> Dict:
        """Export all stations as an ArcGIS-compatible GeoJSON FeatureCollection."""
        features: List[Dict] = []
        for station in self._stations.values():
            props: Dict = {
                "ID": station.id,
                "NAME_EN": station.name_en,
                "NAME_LOCAL": station.name_local,
                "NAME_RU": station.name_ru,
                "THEME": station.theme,
                "LAYER": station.layer,
                "ADDRESS": station.address,
                "MNEMONIC_NOTE": station.mnemonic_note,
                "VOCAB_COUNT": len(station.vocabulary_words),
                "VOCABULARY": ", ".join(
                    f"{w.bashkir} ({w.english})" for w in station.vocabulary_words
                ),
            }
            if station.peg_num:
                props["PEG_NUM"] = station.peg_num
                props["PEG_WORD"] = station.peg_word
                props["KM_FROM_SOURCE"] = station.km_from_source
                props["MEMORY_IMAGE"] = station.memory_image
                props["SOUND_BRIDGE"] = station.sound_bridge

            features.append({
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [station.lng, station.lat],
                },
                "properties": props,
            })

        geojson: Dict = {
            "type": "FeatureCollection",
            "features": features,
        }

        if filepath:
            out = Path(filepath)
            out.parent.mkdir(parents=True, exist_ok=True)
            with open(out, "w", encoding="utf-8") as f:
                json.dump(geojson, f, ensure_ascii=False, indent=2)

        return geojson

    # ── CSV export ─────────────────────────────────────────────────────

    def export_to_csv(self, filepath: str = "vocabulary_export.csv") -> int:
        """Export all vocabulary as a flat CSV. Returns row count."""
        out = Path(filepath)
        out.parent.mkdir(parents=True, exist_ok=True)
        count = 0
        with open(out, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "station_id", "station_name", "layer", "theme",
                "bashkir", "transliteration", "russian", "english",
                "mnemonic", "verified",
            ])
            for station in self._stations.values():
                for w in station.vocabulary_words:
                    writer.writerow([
                        station.id, station.name_en, station.layer, station.theme,
                        w.bashkir, w.transliteration, w.russian, w.english,
                        w.mnemonic, w.verified,
                    ])
                    count += 1
        return count

    # ── Serialization ──────────────────────────────────────────────────

    def to_dict(self) -> Dict:
        return {
            "palace": "ufa_and_belaya",
            "architecture": "nested_hearth",
            "layers": ["ufa_city", "belaya_river"],
            "nested_hearth": {
                "level1": {"name": "Bizhbulyak", "type": "Personal Anchor", "radius_km": 50},
                "level2": {"name": "Ufa", "type": "Cultural Hearth", "radius_km": 300},
                "level3": {"name": "Bashkortostan", "type": "Anthropological Layer", "radius_km": 700},
            },
            "stations": [s.to_dict() for s in self.stations],
            "hearth_connections": [c.to_dict() for c in self._hearth_connections],
            "cross_station_words": CROSS_STATION_WORDS,
        }

    def save(self, filepath: str) -> None:
        out = Path(filepath)
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)

    @classmethod
    def load(cls, filepath: str) -> "MemoryPalaceUfa":
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        stations = [Station.from_dict(s) for s in data.get("stations", [])]
        connections = [
            HearthConnection.from_dict(c) for c in data.get("hearth_connections", [])
        ]
        return cls(stations=stations, hearth_connections=connections)


# ── Default palace builder ──────────────────────────────────────────────────

def _v(bashkir: str, trans: str, russian: str, english: str,
       mnemonic: str = "", verified: bool = True,
       peg_anchor: str = "") -> VocabularyWord:
    """Shorthand factory for VocabularyWord."""
    return VocabularyWord(
        bashkir=bashkir, transliteration=trans, russian=russian,
        english=english, mnemonic=mnemonic, verified=verified,
        peg_anchor=peg_anchor,
    )


def _s(bashkir: str, english: str, phonetic: str = "",
       pattern: str = "", grammar_note: str = "") -> Sentence:
    """Shorthand factory for Sentence."""
    return Sentence(bashkir=bashkir, english=english, phonetic=phonetic,
                    pattern=pattern, grammar_note=grammar_note)


def _p(bashkir: str, english: str, russian: str = "",
       phonetic: str = "", theme: str = "") -> Proverb:
    """Shorthand factory for Proverb."""
    return Proverb(bashkir=bashkir, english=english, russian=russian,
                   phonetic=phonetic, theme=theme)


def _build_default_palace() -> MemoryPalaceUfa:
    """Construct the pre-populated palace with both layers and all vocabulary."""

    stations: List[Station] = []

    # ════════════════════════════════════════════════════════════════════
    #  LAYER 1: UFA CITY WALK (12 stations)
    # ════════════════════════════════════════════════════════════════════

    # ── Station 1: Seven Girls Fountain ─────────────────────────────────
    stations.append(Station(
        id="seven_girls_fountain",
        name_en="Seven Girls Fountain",
        name_local="Ете ҡыҙ фонтаны",
        name_ru="Фонтан Семь девушек",
        address="Lenina Ave, Theatre Square, Ufa",
        lat=54.7248, lng=55.9440,
        theme="mythology", zoom_level=16,
        mnemonic_note=(
            "Seven sisters chose death over captivity — became stars. "
            "Gaskarov choreographed their legend into dance. "
            "Fountain opened 2015 for BRICS summit."
        ),
        mnemonic_scene=(
            "Stand at the fountain. Count seven bronze girls — ете ҡыҙ. "
            "They dance (бейеү) because Gaskarov choreographed their legend. "
            "Look up — seven stars (йондоҙ). The water (һыу) of the fountain "
            "is the lake (күл) they drowned in. A swan (аҡҡош) flies overhead "
            "— Homai watching over her people."
        ),
        vocabulary_words=[
            _v("ете", "yete", "семь", "seven", "Count seven bronze girls"),
            _v("ҡыҙ", "qıź", "девушка", "girl", "Each bronze figure is a ҡыҙ"),
            _v("йондоҙ", "yondoź", "звезда", "star", "Seven sisters became seven stars"),
            _v("күл", "kül", "озеро", "lake", "They drowned in a lake"),
            _v("һыу", "hıw", "вода", "water", "Water of fountain and sacrifice"),
            _v("бейеү", "beyeü", "танец", "dance", "Gaskarov's choreography"),
            _v("ҡош", "qoş", "птица", "bird", "Threads through all mythology"),
            _v("аҡҡош", "aqqoş", "лебедь", "swan", "Homai transforms — аҡ+ҡош"),
            _v("матур", "matur", "красивый", "beautiful", "The girls were beautiful"),
            _v("батыр", "batır", "герой", "hero", "Epic tradition — Ural Batyr"),
            _v("ирек", "irek", "свобода", "freedom", "Chose death over captivity"),
            _v("ғәилә", "ğäilä", "семья", "family", "Seven sisters = one family", verified=False),
            _v("Хомай", "Xomay", "Хумай", "Humai (swan maiden)", "Daughter of Samrau, wife of Ural-batyr"),
            _v("әкиәт", "äkiät", "сказка", "fairy tale", "Stories told at the fountain"),
            _v("риүәйәт", "riüäyät", "легенда", "legend", "The legend of seven sisters"),
            _v("йылға", "yılğa", "река", "river", "The Belaya below the fountain"),
            _v("нур", "nur", "свет", "light", "The light of the stars they became"),
        ],
        sentences=[
            _s("Йылға матур", "The river is beautiful",
               "yıl-GA ma-TUR", "X is beautiful", "No verb needed in equative sentences"),
            _s("Ете ҡыҙ — йондоҙ", "Seven girls are stars",
               "ye-TE qız — yon-DOZ", "X is Y"),
        ],
    ))

    # ── Station 1a: Oufa America ────────────────────────────────────────
    stations.append(Station(
        id="oufa_america",
        name_en="Oufa America",
        name_local="Oufa America",
        name_ru="Уфа Америка",
        address="Verkhnetorgovaya pl. 4, ent.1, fl.4, office 410",
        lat=54.7234, lng=55.9430,
        theme="commerce", zoom_level=18,
        parent_station_id="seven_girls_fountain",
        mnemonic_note=(
            "Physical bridge — American goods imported to the heart of Ufa. "
            "Upper TRADE Square. Entrance 1, Floor 4, Office 410 — the 4s repeat."
        ),
        mnemonic_scene=(
            "Floor 4, Office 410. The 4s repeat. Enter through ишек (door) "
            "number 1. Inside the кибет (shop), American goods laid out — "
            "the bridge made physical. Every package is a бүләк (gift) and "
            "an act of дуҫлыҡ (friendship). The square is named for һатыу (trade)."
        ),
        vocabulary_words=[
            _v("кибет", "kibet", "магазин", "store/shop", "The physical store", verified=False),
            _v("һатыу", "hatıw", "продажа", "sale/trade", "Upper TRADE Square"),
            _v("Америка", "Amerika", "Америка", "America", "The bridge word"),
            _v("Өфө", "Öfö", "Уфа", "Ufa", "Bashkir name for the city"),
            _v("күпер", "küper", "мост", "bridge", "Knowledge bridge made physical", verified=False),
            _v("юл", "yul", "дорога", "road/path", "Path goods travel"),
            _v("тәрәзә", "täräźä", "окно", "window", "Office 410 has a window to America", verified=False),
            _v("ишек", "işek", "дверь", "door", "Entrance 1 — the door", verified=False),
            _v("дуҫ", "duś", "друг", "friend", "Friends across the bridge"),
            _v("бүләк", "büläk", "подарок", "gift", "American goods as gifts", verified=False),
        ],
    ))

    # ── Station 1b: Barakat Restaurant ──────────────────────────────────
    stations.append(Station(
        id="barakat_restaurant",
        name_en="Barakat Restaurant",
        name_local="Барakat ресторан",
        name_ru="Ресторан Баракат",
        address="Verkhnetorgovaya pl. 3",
        lat=54.7237, lng=55.9428,
        theme="food", zoom_level=18,
        parent_station_id="seven_girls_fountain",
        mnemonic_note="Bashkir food steps from the fountain. Tea with milk, not asked. Bishbarmak with five fingers.",
        mnemonic_scene=(
            "The table groans: бишбармаҡ (eat with five fingers), ҡаҙы "
            "(horse sausage), бал (honey from Burzyan bees), сәк-сәк "
            "(tower of fried dough dripping honey). The host pours сәй (tea) "
            "with һөт (milk) — didn't ask. You're the ҡунаҡ (guest). During "
            "Ramadan, this table becomes the iftar — ураҙа broken at sunset."
        ),
        vocabulary_words=[
            _v("аш", "aş", "еда/суп", "food/soup", "Root word of Bashkir cuisine"),
            _v("ит", "it", "мясо", "meat", "#1 in Russia for meat production"),
            _v("ат ите", "at ite", "конина", "horse meat", "Central to Bashkir cuisine"),
            _v("бал", "bal", "мёд", "honey", "National symbol — Burzyan bee"),
            _v("ҡымыҙ", "qımıź", "кумыс", "koumiss", "Fermented mare's milk — national drink"),
            _v("сәй", "säy", "чай", "tea", "'Drink tea' = invitation to a full feast"),
            _v("һөт", "höt", "молоко", "milk", "Always added — guests not asked"),
            _v("ҡаҙы", "qazı", "казы", "horse sausage", "Horse meat sausage delicacy"),
            _v("бишбармаҡ", "bişbarmaq", "бишбармак", "bishbarmak", "'Five fingers' — eaten by hand"),
            _v("сәк-сәк", "säk-säk", "чак-чак", "chak-chak", "Fried dough with honey"),
            _v("бәлеш", "bäleş", "бэлеш", "belish", "Large meat pie"),
            _v("катыҡ", "katıq", "катык", "katyk", "Fermented milk"),
            _v("айран", "ayran", "айран", "ayran", "Diluted katyk drink"),
            _v("ҡорот", "qorot", "корот", "korot", "Dried fermented milk"),
            _v("ауҡат", "awqat", "пища", "meal", "General word for nourishment", verified=False),
            _v("ҡунаҡ", "qunaq", "гость", "guest", "The guest is sacred", verified=False),
            _v("ураҙа", "uraźa", "ураза/пост", "Ramadan fast", "The fast that iftar breaks"),
            _v("яратам", "yaratam", "люблю", "I love", "Мин бал яратам — first sentence"),
            _v("яҡшы", "yaqşı", "хороший", "good", "Бал яҡшы — honey is good"),
            _v("сабантуй", "sabantuy", "сабантуй", "Sabantuy (summer festival)", "Food festival celebration"),
        ],
        sentences=[
            _s("Мин бал яратам", "I love honey",
               "min BAL ya-ra-TAM", "I love X", "SOV order: verb at end"),
            _s("Бал яҡшы", "Honey is good",
               "BAL yaq-SHI", "X is good", "No verb in equative sentences"),
            _s("Бурзян балы — иң яҡшы бал", "Burzyan honey is the best honey",
               "bur-ZYAN ba-LI — ing yaq-SHI BAL", "X is the best Y", "Superlative: иң + adjective"),
            _s("Мин сәй яратам", "I love tea",
               "min SAY ya-ra-TAM", "I love X"),
        ],
    ))

    # ── Station 1c: Gostiny Dvor ────────────────────────────────────────
    stations.append(Station(
        id="gostiny_dvor",
        name_en="Gostiny Dvor",
        name_local="Гостиный двор",
        name_ru="Гостиный двор",
        address="Verkhnetorgovaya area",
        lat=54.7240, lng=55.9445,
        theme="historic_trade", zoom_level=18,
        parent_station_id="seven_girls_fountain",
        mnemonic_note="Historic trade arcade. Trading has happened on this spot for centuries.",
    ))

    # ── Station 1d: Bashkir Opera & Ballet Theatre ──────────────────────
    stations.append(Station(
        id="bashkir_opera_ballet",
        name_en="Bashkir Opera & Ballet Theatre",
        name_local="Башҡорт опера һәм балет театры",
        name_ru="Башкирский театр оперы и балета",
        address="Theatre Square",
        lat=54.7252, lng=55.9435,
        theme="performance", zoom_level=17,
        parent_station_id="seven_girls_fountain",
        mnemonic_note=(
            "Rudolf Nureyev bas-relief here. Gaskarov's Seven Girls dance. "
            "Miras troupe posed for fountain sculptures."
        ),
        mnemonic_scene=(
            "Nureyev's bas-relief is on this building. Inside, the ҡурай "
            "(flute) plays its haunting моң (longing). Dancers perform "
            "Gaskarov's бейеү (dance) of the seven sisters. Each артист "
            "of the Miras troupe posed for the bronze girls outside."
        ),
        vocabulary_words=[
            _v("бейеү", "beyeü", "танец", "dance", "Seven Girls dance originated here"),
            _v("йыр", "yır", "песня", "song", "Preserves oral tradition"),
            _v("көй", "köy", "мелодия", "melody", "The melody that carries the words", verified=False),
            _v("ҡурай", "quray", "курай", "quray (flute)", "National instrument"),
            _v("моң", "moŋ", "мотив/тоска", "motif/longing", "Untranslatable Turkic concept", verified=False),
            _v("театр", "teatr", "театр", "theatre", "The building itself"),
            _v("артист", "artist", "артист", "artist", "Miras troupe posed for fountain"),
            _v("сәхнә", "säxnä", "сцена", "stage", "Where legends come alive", verified=False),
            _v("күңел", "küŋel", "душа/настроение", "soul/mood", "What music reaches", verified=False),
            _v("Урал-батыр", "Ural-batır", "Урал-Батыр", "Ural-Batyr (epic hero)", "Founding myth performed here"),
            _v("кубаир", "kubair", "кубаир", "kubair (epic recitation)", "Oral epic tradition", verified=False),
            _v("сәсән", "säsän", "сэсэн", "sesen (bard/storyteller)", "Keeper of oral tradition", verified=False),
        ],
    ))

    # ── Station 2: Ufa Arena ───────────────────────────────────────────
    stations.append(Station(
        id="ufa_arena",
        name_en="Ufa Arena",
        name_local="Өфө-Арена",
        name_ru="Уфа-Арена",
        address="Lenina st. 114, Ufa",
        lat=54.7332, lng=55.9783,
        theme="hockey", zoom_level=16,
        mnemonic_note=(
            "8,522 seats. Home of Salavat Yulaev since 2007. "
            "Kuznetsov's bird celly in green. Alexei Vasilevskiy guards this net."
        ),
        mnemonic_scene=(
            "Walk into Ufa Arena. The боҙ (ice) gleams. Players in яшел "
            "(green) jerseys — Salavat Yulaev, the батыр (hero) whose name "
            "they carry. Kuznetsov scores, does the ҡош (bird) wave. The "
            "crowd erupts — еңеү (victory)!"
        ),
        vocabulary_words=[
            _v("хоккей", "xokkey", "хоккей", "hockey", "Sport carrying national identity"),
            _v("боҙ", "boź", "лёд", "ice", "Foundation of the game"),
            _v("шайба", "şayba", "шайба", "puck", "Russian loanword"),
            _v("ҡаләүле", "qäläwle", "ворота", "goal", "Where Vasilevskiy guards", verified=False),
            _v("еңеү", "yeŋeü", "победа", "victory", "Gagarin Cup 2011"),
            _v("уйын", "uyın", "игра", "game", "Each game an act of identity"),
            _v("команда", "komanda", "команда", "team", "Named after the national hero"),
            _v("батыр", "batır", "герой", "hero", "Salavat Yulaev on the jerseys"),
            _v("яшел", "yaşel", "зелёный", "green", "Team color — green jerseys"),
            _v("ҡош", "qoş", "птица", "bird", "Kuznetsov's bird celly"),
            _v("тимер", "timer", "железо", "iron/steel", "Blades, industrial Urals", verified=False),
            _v("яңы", "yaŋı", "новый", "new", "Kuznetsov's new beginning", verified=False),
            _v("көс", "kös", "сила", "strength/force", "Power of the team", verified=False),
        ],
        sentences=[
            _s("Был уйын яҡшы", "This game is good",
               "BIL u-YIN yaq-SHI", "X is good"),
        ],
    ))

    # ── Station 3: Salavat Yulaev Monument ─────────────────────────────
    stations.append(Station(
        id="salavat_yulaev_monument",
        name_en="Salavat Yulaev Monument",
        name_local="Салауат Юлаев һәйкәле",
        name_ru="Памятник Салавату Юлаеву",
        address="Salavat Yulaev Square, Belaya River bluff",
        lat=54.7192, lng=55.9243,
        theme="hero_identity", zoom_level=16,
        mnemonic_note=(
            "9-meter bronze on horseback, 1967. Only 3 points of support. "
            "Overlooks Agidel (Belaya) River. "
            "The hero who fought Catherine the Great. Also a poet."
        ),
        mnemonic_scene=(
            "9 meters of bronze. Salavat rides his ат (horse) above the "
            "Ағиҙел (Belaya River). Both батыр (hero) and шағир (poet). "
            "Only 3 points of support — his ат barely touching the ер (earth). "
            "Below, the river carries the dreams of the халыҡ (people)."
        ),
        vocabulary_words=[
            _v("Салауат", "Salawat", "Салават", "Salavat", "'Prayer' in Arabic"),
            _v("батыр", "batır", "герой", "hero", "He fought Catherine the Great"),
            _v("ат", "at", "лошадь", "horse", "Equestrian statue, 3 points of support"),
            _v("Ағиҙел", "Ağiźel", "Белая", "Belaya (White River)", "Sacred river of Bashkir poetry"),
            _v("ер", "yer", "земля", "earth/land", "The land he fought for"),
            _v("халыҡ", "xalıq", "народ", "people/nation", "He fought for his people"),
            _v("ирек", "irek", "свобода", "freedom", "Freedom from imperial Russia"),
            _v("көрәш", "köräş", "борьба", "struggle/wrestling", "Both sport and resistance", verified=False),
            _v("ҡылыс", "qılıs", "сабля", "saber", "His saber is in the National Museum"),
            _v("ҡыйыулыҡ", "qıyıwlıq", "смелость", "courage/bravery", "The defining trait", verified=False),
            _v("шағир", "şağir", "поэт", "poet", "Salavat was also a poet"),
            _v("тау", "taw", "гора", "mountain", "The Urals he defended"),
            _v("мираҫ", "miraś", "наследие", "legacy", "His legacy lives in the mountains"),
            _v("мәхәббәт", "mäxäbbät", "любовь", "love", "Love defeats Kahkaha in the epic"),
            _v("йән", "yän", "душа", "soul", "The soul of a hero lives forever"),
        ],
        sentences=[
            _s("Мин тауҙы күрәм", "I see the mountain",
               "min tau-ZI kü-RAM", "I see X", "Accusative case: -ды/-ҙы for direct object"),
            _s("Тау матур", "The mountain is beautiful",
               "TAU ma-TUR", "X is beautiful"),
        ],
        proverbs=[
            _p("Батыр үлмәй, аты ҡала", "A hero doesn't die, his name remains",
               "Герой не умирает, имя остаётся", "ba-TIR ul-MAY, a-TI qa-LA", "heroism"),
        ],
    ))

    # ── Station 4: National Museum of Bashkortostan ────────────────────
    stations.append(Station(
        id="national_museum",
        name_en="National Museum of Bashkortostan",
        name_local="Башҡортостан Милли музейы",
        name_ru="Национальный музей Республики Башкортостан",
        address="near Sovetskaya, Ufa",
        lat=54.7223, lng=55.9477,
        theme="language_history", zoom_level=16,
        mnemonic_note=(
            "Salavat Yulaev's saber and saddle. Burzyan bee exhibit. "
            "Archaeological finds. Ibn Fadlan recorded first info in 922 AD. "
            "Three scripts: Arabic -> Latin -> Cyrillic."
        ),
        mnemonic_scene=(
            "Walk through the halls. Salavat's ҡылыс (saber) and saddle. "
            "The бал ҡорттары (bees) exhibit — Burzyan bees, ancient wild-hive "
            "beekeeping. The word башҡорт itself might mean 'bee head keeper.' "
            "Ibn Fadlan walked through this land in 922. Three alphabets on "
            "display: Arabic -> Latin -> Cyrillic."
        ),
        vocabulary_words=[
            _v("тарих", "tarix", "история", "history", "Preserved in the museum"),
            _v("тел", "tel", "язык", "language", "Frontline of cultural survival"),
            _v("һүҙ", "hüź", "слово", "word", "Each word is a battle won or lost"),
            _v("китап", "kitap", "книга", "book", "Arabic loanword"),
            _v("яҙыу", "yaźıw", "письмо/писать", "writing", "Three scripts displayed"),
            _v("белем", "belem", "знание", "knowledge", "What the museum preserves", verified=False),
            _v("ҡәҙим", "qäźim", "древний", "ancient", "Ibn Fadlan, 922 AD", verified=False),
            _v("борон", "boron", "давно", "long ago", "Deep past the museum contains", verified=False),
            _v("бал ҡорттары", "bal qorttarı", "пчёлы", "bees", "Burzyan bee exhibit"),
            _v("ҡомартҡы", "qomartqı", "экспонат", "exhibit/artifact", "Each object tells a story", verified=False),
            _v("Ибн Фаҙлан", "Ibn Faźlan", "Ибн Фадлан", "Ibn Fadlan", "First to write about Bashkirs, 922 AD"),
            _v("башҡорт", "başqort", "башкир", "Bashkir", "'Wolf-leader' or 'bee head'"),
            _v("мәктәп", "mäktäp", "школа", "school", "Language taught in schools — or not"),
            _v("уҡытыусы", "uqıtıwsı", "учитель", "teacher", "Teachers of Bashkir language"),
            _v("грамматика", "grammatika", "грамматика", "grammar", "Six cases, vowel harmony, SOV"),
        ],
        sentences=[
            _s("Башҡорт теле — ул киләсәктең асылы",
               "The Bashkir language is the essence of the future",
               "bash-QORT te-LE — ul ki-la-sak-TENG a-sı-LI",
               "X language is the essence of Y",
               "Genitive case: -ның/-нең shows possession"),
        ],
    ))

    # ── Station 5: Museum of Archaeology & Ethnography ─────────────────
    stations.append(Station(
        id="museum_archaeology",
        name_en="Museum of Archaeology & Ethnography",
        name_local="Археология һәм этнография музейы",
        name_ru="Музей археологии и этнографии",
        address="525m from Verkhnetorgovaya Square",
        lat=54.7270, lng=55.9500,
        theme="artifacts", zoom_level=16,
        mnemonic_note="Traditional garb, handicrafts, fossils. Mammoth bones. Tamga clan marks.",
        mnemonic_scene=(
            "Fossils and fabric. Mammoth һөйәк (bones) beside delicate кейем "
            "(clothing). Each тамға (clan mark) is a family signature from "
            "before writing. A бөркөт (eagle) spreads its wings on the coat "
            "of arms."
        ),
        vocabulary_words=[
            _v("ғөрөф-ғәҙәт", "ğöröf-ğäźät", "традиция", "tradition", "Customs passed down", verified=False),
            _v("кейем", "keyem", "одежда", "clothing", "Traditional garments on display", verified=False),
            _v("тамға", "tamğa", "тамга", "tamga (clan mark)", "Ancient Turkic clan symbols", verified=False),
            _v("йорт", "yort", "дом/юрта", "house/yurt", "Nomadic past"),
            _v("ҡоҙғон", "qoźğon", "раскопки", "excavation", "Archaeological digs", verified=False),
            _v("һөйәк", "höyäk", "кость", "bone", "Mammoth bones", verified=False),
            _v("таш", "taş", "камень", "stone", "Stone tools, geological specimens"),
            _v("тимер", "timer", "железо", "iron", "Iron Age artifacts"),
            _v("ҡурай", "quray", "курай", "quray", "Traditional instruments"),
            _v("бөркөт", "börkot", "орёл", "eagle", "Eagle on Bashkir coat of arms"),
            _v("Шүлгәнташ", "Şülgäntaş", "Шульганташ", "Shulgan-Tash (cave)", "14,000-year-old cave paintings"),
            _v("Аҡбуҙат", "Aqbuzat", "Акбузат", "Akbuzat (winged horse)", "Mythical steed of Ural-batyr"),
            _v("баба", "baba", "дед/предок", "grandfather/ancestor", "Ancestors who made these artifacts"),
            _v("рух", "rux", "дух", "spirit", "Spirit preserved in artifacts"),
        ],
    ))

    # ── Station 6: Lala Tulpan Mosque ──────────────────────────────────
    stations.append(Station(
        id="lala_tulpan_mosque",
        name_en="Lala Tulpan Mosque",
        name_local="Ләлә Тюльпан мәсете",
        name_ru="Мечеть Ляля-Тюльпан",
        address="Ufa",
        lat=54.7505, lng=56.0175,
        theme="sacred_islam", zoom_level=15,
        mnemonic_note=(
            "Tulip-shaped 53m twin minarets. 1000 worshippers. Built 1998. "
            "The Naqshbandi murshid says: 'We do not see God, but God sees you.'"
        ),
        mnemonic_scene=(
            "Twin minarets shaped like ләлә (tulips), 53 meters tall. 1,000 "
            "worshippers inside. During ураҙа (Ramadan), the ифтар "
            "(fast-breaking) here is simultaneously Muslim and Bashkir. "
            "The ҙикер (dhikr) at Ural Batyr's grave merges Islamic remembrance "
            "with indigenous landscape."
        ),
        vocabulary_words=[
            _v("мәсет", "mäset", "мечеть", "mosque", "The mosque itself", verified=False),
            _v("намаҙ", "namaź", "намаз", "prayer (salah)", "Five daily prayers"),
            _v("Алла", "Alla", "Аллах", "God (Allah)", "Murshid's quote"),
            _v("иман", "iman", "вера", "faith", "Inner conviction", verified=False),
            _v("ураҙа", "uraźa", "ураза/пост", "Ramadan fast", "Month of fasting"),
            _v("ифтар", "iftar", "ифтар", "iftar", "Islam meets Bashkir gathering"),
            _v("ҙикер", "źiker", "зикр", "dhikr (remembrance)", "Sufi practice"),
            _v("тәүбә", "täwbä", "покаяние", "repentance", "Turning toward God", verified=False),
            _v("күңел", "küŋel", "сердце/душа", "heart/soul", "'Heart ethnography'", verified=False),
            _v("нур", "nur", "свет", "light", "Divine light", verified=False),
            _v("ләлә", "lälä", "тюльпан", "tulip", "Tulip-shaped minarets"),
            _v("ғибәҙәт", "ğibäźät", "поклонение", "worship", "Act of worship", verified=False),
            _v("Тәңре", "Täŋre", "Тенгри", "Tengri (sky god)", "Pre-Islamic Turkic sky deity"),
            _v("мәсет", "mäset", "мечеть", "mosque", "Sacred architecture", verified=False),
        ],
    ))

    # ── Station 7: Monument Druzhby ────────────────────────────────────
    stations.append(Station(
        id="monument_druzhby",
        name_en="Monument Druzhby",
        name_local="Дуҫлыҡ монументы",
        name_ru="Монумент Дружбы",
        address="Former Ufa Kremlin site, Belaya River",
        lat=54.7138, lng=55.9225,
        theme="history_colonialism", zoom_level=16,
        mnemonic_note=(
            "On site of former Ufa Kremlin (16th c fortress). "
            "Spire commemorates 'voluntary accession' to Russia — contested framing. "
            "Overlooks Belaya River."
        ),
        mnemonic_scene=(
            "A spire rises where the Ufa Kremlin once stood — the ҡала "
            "(fortress) Russia built. The monument celebrates 'дуҫлыҡ' "
            "(friendship) — the 'voluntary accession' of 1557. But below, "
            "the Ағиҙел remembers Salavat Yulaev, who fought against this "
            "same Рәсәй (Russia) 200 years later."
        ),
        vocabulary_words=[
            _v("дуҫлыҡ", "duślıq", "дружба", "friendship", "Whose friendship?"),
            _v("дуҫ", "duś", "друг", "friend", "From Turkic dost"),
            _v("ҡала", "qala", "крепость/город", "fortress/city", "Ufa Kremlin stood here"),
            _v("империя", "imperiya", "империя", "empire", "The empire that absorbed Bashkortostan"),
            _v("килешеү", "kileşeü", "договор", "agreement/treaty", "'Voluntary accession' — contested", verified=False),
            _v("хәҡиҡәт", "xäqiqät", "правда", "truth", "Whose truth?", verified=False),
            _v("тарих", "tarix", "история", "history", "Written by the conqueror"),
            _v("Рәсәй", "Räsäy", "Россия", "Russia", "Bashkir name for Russia"),
            _v("Ағиҙел", "Ağiźel", "Белая", "Belaya River", "River below — boundary and lifeline"),
            _v("ваҡыт", "waqıt", "время", "time", "Time has reframed this 'friendship'", verified=False),
            _v("конституция", "konstitutsiya", "конституция", "constitution", "The legal foundation"),
            _v("бәйсезлек", "bäyseźlek", "независимость", "independence", "What activists seek"),
            _v("ватандаш", "watandaş", "гражданин", "citizen", "Citizens of the republic"),
        ],
        proverbs=[
            _p("Ағас тамырынан ныҡлы", "A tree is strong from its roots",
               "Дерево крепко корнями", "a-GAS ta-mı-rı-NAN nıq-LI", "identity"),
        ],
    ))

    # ── Station 8: Congress Hall ───────────────────────────────────────
    stations.append(Station(
        id="congress_hall",
        name_en="Congress Hall",
        name_local="Конгресс-холл",
        name_ru="Конгресс-холл",
        address="Near Salavat Yulaev monument",
        lat=54.7197, lng=55.9245,
        theme="politics", zoom_level=16,
        mnemonic_note=(
            "BRICS 2015 summit. Where decisions about Bashkir rights are made. "
            "2018 law ending mandatory Bashkir in schools."
        ),
        mnemonic_scene=(
            "Glass and steel. Where modern хөкүмәт (government) meets. "
            "BRICS 2015 summit was held here — the Seven Girls Fountain was "
            "built for that event. The 2018 ҡанун (law) making Bashkir no "
            "longer mandatory in schools was decided in buildings like this."
        ),
        vocabulary_words=[
            _v("хөкүмәт", "xökümat", "правительство", "government", "Seat of modern power"),
            _v("ҡарар", "qarar", "решение", "decision", "Decisions about Bashkir land", verified=False),
            _v("хоҡуҡ", "xoquq", "право", "right (legal)", "Indigenous rights", verified=False),
            _v("ҡанун", "qanun", "закон", "law", "Laws suppressing language", verified=False),
            _v("йыйылыш", "yıyılış", "собрание", "gathering/assembly", "Political gathering", verified=False),
            _v("һүҙ", "hüź", "слово", "word", "Alsynov jailed for his words"),
            _v("сәйәсәт", "säyäsät", "политика", "politics", "Arena of power", verified=False),
            _v("мәғлүмәт", "mäğlümät", "информация", "information", "What flows through the bridge", verified=False),
            _v("иркенлек", "irkenlek", "свобода", "freedom", "Constitutional freedom"),
            _v("парламент", "parlament", "парламент", "parliament", "The seat of power"),
            _v("сайлау", "saylau", "выборы", "election", "Democratic process"),
            _v("хоҡуҡ", "xoquq", "право", "right (legal)", "Indigenous rights"),
        ],
        sentences=[
            _s("Башҡортостан — беҙҙең ил", "Bashkortostan is our country",
               "bash-qor-tos-TAN — beź-ŹENG IL", "X is our Y"),
        ],
        proverbs=[
            _p("Халыҡ көсө — таш тишә", "The people's strength pierces stone",
               "Сила народа — камень пробьёт", "xa-LIQ kö-SÖ — TASH ti-SHA", "sovereignty"),
        ],
    ))

    # ════════════════════════════════════════════════════════════════════
    #  LAYER 2: BELAYA RIVER JOURNEY (6 stations, 1,430 km)
    #  Lorayne Major/Peg System
    # ════════════════════════════════════════════════════════════════════

    # ── Belaya 1: Mount Iremel ─────────────────────────────────────────
    stations.append(Station(
        id="belaya_iremel",
        name_en="Mount Iremel",
        name_local="Иремел тауы",
        name_ru="Иремел",
        address="Southern Urals, source of Belaya River",
        lat=54.51, lng=58.84,
        theme="source", layer="belaya_river",
        peg_num="PEG 1 (T/D)", peg_word="TIDY",
        km_from_source=0, is_hearth=False, hearth_type="outer",
        mnemonic_note="Sacred summit — the very source of the White River.",
        memory_image=(
            "A pristinely TIDY, snow-white mountain peak — the very source of "
            "the White River. Clean snow as pure as the word 'Belaya.' The "
            "mountain itself IS the peg, standing upright like the number 1."
        ),
        sound_bridge="IREMEL -> 'I REMAIN' — something ancient that remains, a sacred summit",
        storymap_media="https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Mount_Iremel.jpg/1280px-Mount_Iremel.jpg",
        vocabulary_words=[
            _v("таў", "TAW", "гора", "mountain", "", peg_anchor="TOE = T-sound -> Tidy tower"),
            _v("ҡар", "QAR", "снег", "snow", "", peg_anchor="CAR buried in snow"),
            _v("башы", "BA-shih", "вершина", "summit / head", "", peg_anchor="BASH = top, head, capital"),
            _v("ғиззәт", "ghiz-ZAT", "священный", "sacred", "", peg_anchor="Gizzard = gut-feeling of the sacred"),
            _v("нигеҙ", "ni-GEZ", "основание", "foundation / origin", "", peg_anchor="KNEES = the foundation of standing"),
            _v("Ямантау", "Yamantaw", "Ямантау", "Yamantau (Bad Mountain)", "1,640m — highest peak in Southern Urals"),
            _v("урман", "urman", "лес", "forest", "Forest surrounding the sacred summit"),
            _v("ел", "yel", "ветер", "wind", "Wind on the summit path"),
        ],
        sentences=[
            _s("Был тау", "This is a mountain",
               "BIL TAU", "This is X", "No verb needed in equative sentences"),
            _s("Һыу таудан килә", "Water comes from the mountain",
               "HIW tau-DAN ki-LA", "X comes from Y", "Ablative case: -дан/-тан for source"),
        ],
        proverbs=[
            _p("Һыу — тереклек сишмәһе", "Water is the spring of life",
               "Вода — источник жизни", "HIW — te-rek-LEK shish-ma-HE", "nature"),
        ],
    ))

    # ── Belaya 2: Beloretsk ────────────────────────────────────────────
    stations.append(Station(
        id="belaya_beloretsk",
        name_en="Beloretsk",
        name_local="Белорет",
        name_ru="Белорецк",
        address="Beloretsk, Bashkortostan",
        lat=53.97, lng=58.40,
        theme="industry", layer="belaya_river",
        peg_num="PEG 2 (N/N)", peg_word="NEON",
        km_from_source=300, is_hearth=False, hearth_type="outer",
        mnemonic_note="White iron-forge waters — Belaya runs through steel and snow.",
        memory_image=(
            "NEON lights reflecting off white (belo) iron-forge waters — Belaya "
            "runs through steel and snow. A neon watch glows on a white wrist: "
            "'Retsk' = 'Wrist'. The industrial fires glow like a neon sign."
        ),
        sound_bridge="BELO-RETSK -> BELO (white) + RETSK (wrist sound) -> White Wrist Watch glowing NEON",
        storymap_media="https://upload.wikimedia.org/wikipedia/commons/thumb/3/37/Belaya_river.jpg/1280px-Belaya_river.jpg",
        vocabulary_words=[
            _v("аҡ", "AQ", "белый", "white", "", peg_anchor="AK = AQua = white water"),
            _v("тимер", "ti-MER", "железо / сталь", "iron / steel", "", peg_anchor="TIMER ticking in steel"),
            _v("ут", "OOT", "огонь", "fire", "", peg_anchor="OOT = foot near fire"),
            _v("ҡала", "qa-LA", "город", "city", "", peg_anchor="QA-LA = HOLLA at the city"),
            _v("эш", "ESH", "труд / работа", "work / labor", "", peg_anchor="ESH = ETCH in metal"),
            _v("болат", "bolat", "сталь", "steel", "Beloretsk steel works"),
            _v("оҫта", "osta", "мастер", "craftsman/master", "Master smiths of Beloretsk"),
            _v("завод", "zavod", "завод", "factory/plant", "Beloretsk Metallurgical Plant"),
        ],
    ))

    # ── Belaya 3: Sterlitamak ──────────────────────────────────────────
    stations.append(Station(
        id="belaya_sterlitamak",
        name_en="Sterlitamak",
        name_local="Стәрлетамаҡ",
        name_ru="Стерлитамак",
        address="Sterlitamak, Bashkortostan",
        lat=53.63, lng=55.93,
        theme="geology", layer="belaya_river",
        peg_num="PEG 3 (M/M)", peg_word="MUMMY",
        km_from_source=700, is_hearth=False, hearth_type="outer",
        mnemonic_note="River narrows at the throat (тамаҡ). White limestone tombs.",
        memory_image=(
            "Ancient Bashkir MUMMIES preserved in white limestone tombs along "
            "the riverbank — STIR-LEE-ta-mock. A mummy stirring in stillness."
        ),
        sound_bridge="STERLI-TAMAQ -> 'STIR-LEE-throat' (тамаҡ = throat/neck in Bashkir!)",
        storymap_media="https://upload.wikimedia.org/wikipedia/commons/thumb/c/c3/Sterlitamak_panorama.jpg/1280px-Sterlitamak_panorama.jpg",
        vocabulary_words=[
            _v("тамаҡ", "ta-MAQ", "горло / горловина", "throat / river narrows", "", peg_anchor="TAMAK = the river's throat"),
            _v("таш", "TASH", "камень", "stone / rock", "", peg_anchor="TASH = TRASH turned to stone"),
            _v("ер", "YER", "земля / место", "earth / place", "", peg_anchor="YER = YEAR in the earth"),
            _v("ҡыуыш", "qih-WUSH", "пещера", "cave / shelter", "", peg_anchor="QUIVISH = quivering in a cave"),
            _v("халыҡ", "ha-LIQ", "народ", "people / nation", "", peg_anchor="HALEEK = the people call out"),
            _v("Торатау", "Torataw", "Торатау", "Toratau (sacred shihan)", "Ancient coral reef, sacred mountain"),
            _v("Ҡоштау", "Qoştaw", "Куштау", "Kushtau (twin mountain)", "Eco-protest site 2020"),
            _v("шиһан", "şihan", "шихан", "shihan (isolated hill)", "380-million-year-old coral reefs"),
            _v("диңгеҙ", "diŋgeź", "море", "sea", "Ancient sea that formed the shihans"),
        ],
    ))

    # ── Belaya 4: Ufa — The Hearth ─────────────────────────────────────
    stations.append(Station(
        id="belaya_ufa",
        name_en="Ufa — The Hearth",
        name_local="Өфө",
        name_ru="Уфа",
        address="Confluence of Ufa and Belaya rivers",
        lat=54.74, lng=55.96,
        theme="hearth", layer="belaya_river",
        peg_num="PEG 4 (R/R)", peg_word="ROWER",
        km_from_source=900, is_hearth=True, hearth_type="hearth",
        mnemonic_note="Two rivers, two names, one Hearth. The rower is you.",
        memory_image=(
            "A ROWER rowing white rapids where the Уфа River meets the Агидел "
            "(Belaya) — two rivers, two names, one Hearth. The rower is you. "
            "YOU-FAH! The paddle strikes the confluence and the whole city "
            "ignites like a second sun on the water."
        ),
        sound_bridge="УФА / ӨФӨ -> OOF-ah -> 'YOU-FAH!' — the exhale of arrival, of coming home",
        storymap_media="https://upload.wikimedia.org/wikipedia/commons/thumb/6/60/Ufa_panorama.jpg/1280px-Ufa_panorama.jpg",
        vocabulary_words=[
            _v("өй", "OY", "дом", "home / house", "", peg_anchor="OY! Home at last"),
            _v("йылы", "YIH-lih", "тёплый", "warm / warmth", "", peg_anchor="YILLI = feel the hearth's warmth"),
            _v("ағыс", "a-GHIS", "течение", "river current / flow", "", peg_anchor="AGIS = the river guides us"),
            _v("ҡойылыш", "qoh-YIH-lish", "слияние / устье", "confluence / meeting", "", peg_anchor="QOYILISH = two things coiling together"),
            _v("Ватан", "va-TAN", "Родина / Отечество", "Homeland / Fatherland", "", peg_anchor="WATAN = WHAT-AN amazing homeland"),
            _v("яҡын", "ya-QIN", "близкий", "close / near / dear", "", peg_anchor="YAQ-IN = aching closeness"),
            _v("ағыу", "a-GHEW", "течь", "to flow", "", peg_anchor="AGEW = always flowing onward"),
            _v("Өфө", "OH-foh", "Уфа", "Ufa (city name)", "", peg_anchor="OHFOH = the breath of the city"),
            _v("килә", "ki-LA", "приходит", "comes/is coming", "", peg_anchor="KEELA = keen arrival"),
            _v("барам", "ba-RAM", "я иду", "I go", "", peg_anchor="BARAM = I go barreling forward"),
            _v("күрәм", "kü-RAM", "я вижу", "I see", "", peg_anchor="KURAM = cure for blindness"),
            _v("мин", "MIN", "я", "I", "", peg_anchor="MIN = minimum of self, beginning of speech"),
        ],
        sentences=[
            _s("Мин Өфөгә барам", "I am going to Ufa",
               "MIN ö-fö-GA ba-RAM", "I am going to X", "Dative case: -ға/-гә for destination"),
            _s("Ағиҙел — беҙҙең йылға", "Agidel is our river",
               "a-ği-ZEL — beź-ŹENG yıl-GA", "X is our Y"),
        ],
    ))

    # ── Belaya 5: Birsk ────────────────────────────────────────────────
    stations.append(Station(
        id="belaya_birsk",
        name_en="Birsk",
        name_local="Бирск",
        name_ru="Бирск",
        address="Birsk, Bashkortostan",
        lat=55.42, lng=55.51,
        theme="nature", layer="belaya_river",
        peg_num="PEG 5 (L/L)", peg_word="LILY",
        km_from_source=1200, is_hearth=False, hearth_type="outer",
        mnemonic_note="White lilies on the birch-white Belaya banks. BIRSK = BURST.",
        memory_image=(
            "White LILIES blooming on the birch-white Belaya banks at Birsk. "
            "BIRSK sounds like BURST — water bursting through white lily "
            "fields. A birch tree drops lily-white petals into the current."
        ),
        sound_bridge="BIRSK -> BURST -> BIRCH + LURE -> White lilies bursting from birch roots",
        storymap_media="https://upload.wikimedia.org/wikipedia/commons/thumb/5/5d/Birsk_Belaya.jpg/1280px-Birsk_Belaya.jpg",
        vocabulary_words=[
            _v("сәскә", "SAS-ka", "цветок", "flower", "", peg_anchor="SASKA = Saskatchewan flower fields"),
            _v("ялан", "ya-LAN", "луг / поляна", "meadow / clearing", "", peg_anchor="YALAN = lay on the meadow"),
            _v("тартыу", "tar-TIW", "притяжение / тяга", "pull / draw / attraction", "", peg_anchor="TARTIYOO = tartan pulls you in"),
            _v("аға", "a-GHA", "старший брат", "elder brother", "", peg_anchor="AGA = the AGA Khan, an elder"),
            _v("балыҡ", "ba-LIQ", "рыба", "fish", "", peg_anchor="BALIQ = belly of a large fish"),
            _v("нәҫел", "näsel", "поколение / род", "generation / lineage", "Ancestral lineage along the river"),
            _v("тереклек", "tereklek", "жизнь / бытие", "life / existence", "Life sustained by the river"),
        ],
    ))

    # ── Belaya 6: Kama Confluence ──────────────────────────────────────
    stations.append(Station(
        id="belaya_kama",
        name_en="Kama Confluence",
        name_local="Ҡама ҡуйылышы",
        name_ru="Устье Камы",
        address="Belaya-Kama confluence",
        lat=55.90, lng=54.00,
        theme="confluence", layer="belaya_river",
        peg_num="PEG 6 (SH/J)", peg_word="SHOE",
        km_from_source=1430, is_hearth=False, hearth_type="outer",
        mnemonic_note="End of the journey. White Agidel meets darker Kama. KAMA = COMMA.",
        memory_image=(
            "A white SHOE floating at the royal junction where white Агидел "
            "meets the darker Кама — the shoe's laces tie the two rivers "
            "together forever. КАМА sounds like COMMA — a punctuation mark, "
            "a pause before the Volga, before the sea."
        ),
        sound_bridge="KAMA -> COMMA — a pause, a breath, the end of the palace journey. Shoe floats on.",
        storymap_media="https://upload.wikimedia.org/wikipedia/commons/thumb/7/7c/Kama_River.jpg/1280px-Kama_River.jpg",
        vocabulary_words=[
            _v("ҡойылыу", "qoh-yih-LIW", "впадать / сливаться", "to flow into / confluence", "", peg_anchor="QOYILIW = coiling together at the end"),
            _v("тамам", "ta-MAM", "готово / конец", "finished / complete", "", peg_anchor="TAMAM = da-MA-MA = done!"),
            _v("юл", "YOOL", "дорога / путь", "road / journey", "", peg_anchor="YOOL = YULE = the journey ends"),
            _v("ирек", "i-REK", "свобода", "freedom", "", peg_anchor="IREK = free as a river to the sea"),
            _v("хуш", "HOOSH", "прощай", "farewell", "", peg_anchor="HOOSH = whoosh of departing water"),
            _v("мираҫ", "miraś", "наследие", "legacy/heritage", "The river carries the legacy forward"),
            _v("мәңге", "mäŋge", "вечность", "eternity", "Eternal flow toward the Volga"),
        ],
        proverbs=[
            _p("Кешеләр тәндәре менән түгел, ә изге эштәре менән мәңге йәшәйҙәр",
               "People live forever not through their bodies, but through their good deeds",
               "Люди живут вечно не телом, а добрыми делами",
               "ke-she-LAR tän-dä-RE me-NÄN tü-GEL, ä iz-GE eş-tä-RE me-NÄN mäŋ-GE yä-şäy-ŹAR",
               "legacy"),
        ],
    ))

    # ── Hearth connections ─────────────────────────────────────────────
    connections = [
        HearthConnection("belaya_iremel", "belaya_ufa", "Sacred Source -> Homeland Capital", "spiritual"),
        HearthConnection("belaya_beloretsk", "belaya_ufa", "Industrial Iron -> Cultural Heart", "economic"),
        HearthConnection("belaya_sterlitamak", "belaya_ufa", "People's Throat -> Voice of Bashkortostan", "political"),
        HearthConnection("belaya_birsk", "belaya_ufa", "River Meadow -> Urban Memory", "natural"),
        HearthConnection("belaya_kama", "belaya_ufa", "Final Freedom -> Eternal Rodina", "transcendental"),
    ]

    return MemoryPalaceUfa(stations=stations, hearth_connections=connections)


def get_default_palace() -> MemoryPalaceUfa:
    """Return the pre-populated palace with both Ufa city and Belaya River layers."""
    return _build_default_palace()
