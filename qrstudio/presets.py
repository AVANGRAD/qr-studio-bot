from __future__ import annotations

from dataclasses import dataclass, field

from .colors import ColorSpec, Gradient

WHITE = (255, 255, 255, 255)
BLACK = (17, 17, 17, 255)


@dataclass(frozen=True)
class Palette:
    key: str
    name: str
    fg: ColorSpec
    bg: ColorSpec = WHITE
    accent: ColorSpec | None = None
    shape: ColorSpec | None = None
    shape_accent: ColorSpec | None = None
    outer_bg: ColorSpec = WHITE


@dataclass(frozen=True)
class Preset:
    key: str
    name: str
    shape: str
    module_style: str
    eye_style: str
    palette: str
    logo_mode: str = "plate"
    tags: tuple[str, ...] = field(default_factory=tuple)


PALETTES: dict[str, Palette] = {
    "mono": Palette("mono", "Чёрно-белый", "#101010", "#FFFFFF", "#101010", "#101010", "#6B6B6B"),
    "gold": Palette(
        "gold", "Золото", "#5C4314", "#FFF9EC", "#C9A227",
        Gradient(((201, 162, 39, 255), (122, 92, 24, 255)), angle=35),
        "#F3E2A0",
    ),
    "red": Palette(
        "red", "Красный halftone", "#A50F2D", "#FFF4F1", "#E63946",
        Gradient(((179, 18, 46, 255), (110, 8, 28, 255)), angle=30), "#FFB4A8",
    ),
    "blue": Palette(
        "blue", "Синие точки", "#0B4F9C", "#F3F9FF", "#2D7DD2",
        Gradient(((45, 125, 210, 255), (11, 79, 156, 255)), angle=25), "#A7D3F5",
    ),
    "purple": Palette(
        "purple", "Фиолетовая мозаика", "#4B1766", "#FBF4FF", "#9B5DE5",
        Gradient(((155, 93, 229, 255), (75, 23, 102, 255)), angle=40), "#D9B8FF",
    ),
    "green": Palette(
        "green", "Зелёные листья", "#1B5E20", "#F4FBF3", "#4CAF50",
        Gradient(((76, 175, 80, 255), (27, 94, 32, 255)), angle=35), "#B7DFB8",
    ),
    "magenta": Palette(
        "magenta", "Маджента", "#A30063", "#FFF0F8", "#FF4FA3",
        Gradient(((255, 79, 163, 255), (163, 0, 99, 255)), angle=20), "#FFC1E0",
    ),
    "navy": Palette(
        "navy", "Тёмно-синий", "#0A1F44", "#F2F6FF", "#1E3A8A",
        Gradient(((30, 58, 138, 255), (10, 31, 68, 255)), angle=45), "#8FA9D9",
    ),
    "khaki": Palette(
        "khaki", "Хаки", "#3F471B", "#F8F7ED", "#7C8445",
        Gradient(((108, 116, 61, 255), (63, 71, 27, 255)), angle=30), "#C9CFA0",
    ),
    "orange": Palette(
        "orange", "Оранжевый градиент", "#9E3300", "#FFF7EF", "#FF7A00",
        Gradient(((255, 158, 44, 255), (230, 81, 0, 255)), angle=35), "#FFD0A3",
    ),
    "neon": Palette(
        "neon", "Неон", "#081018", "#F0FFF9", "#00E5A8",
        Gradient(((0, 229, 168, 255), (0, 179, 255, 255)), angle=30), "#8CFFF0",
    ),
    "watercolor": Palette(
        "watercolor", "Акварель", "#3A2E5C", "#FFF9F2",
        Gradient(((244, 162, 97, 255), (231, 111, 81, 255), (42, 157, 143, 255)), angle=20),
        Gradient(((123, 108, 168, 255), (244, 162, 97, 255)), angle=40), "#FFE0C2",
    ),
    "metal": Palette(
        "metal", "Металл", "#2B2F36", "#F4F6F8",
        Gradient(((154, 164, 178, 255), (229, 233, 240, 255), (107, 114, 128, 255)), angle=45),
        Gradient(((107, 114, 128, 255), (43, 47, 54, 255)), angle=30), "#D7DCE5",
    ),
    "wood": Palette(
        "wood", "Дерево", "#3E2723", "#FFF8F0", "#8D6E63",
        Gradient(((161, 136, 127, 255), (78, 52, 46, 255)), angle=25), "#D7BFA8",
    ),
    "pastel": Palette(
        "pastel", "Пастель", "#5C4B8A", "#FFFDF7",
        Gradient(((247, 178, 217, 255), (167, 216, 240, 255), (184, 224, 176, 255)), angle=20),
        Gradient(((247, 178, 217, 255), (167, 216, 240, 255)), angle=35), "#EADFF5",
    ),
    "berry": Palette(
        "berry", "Ягодный", "#5B0F33", "#FFF4F8", "#C2185B",
        Gradient(((198, 24, 91, 255), (91, 15, 51, 255)), angle=30), "#F8BBD0",
    ),
    "ocean": Palette(
        "ocean", "Океан", "#064E5B", "#F0FDFF", "#00A6A6",
        Gradient(((0, 166, 166, 255), (6, 78, 91, 255)), angle=35), "#A7E8E5",
    ),
    "sunset": Palette(
        "sunset", "Закат", "#6A1B2A", "#FFF8F0", "#F4511E",
        Gradient(((244, 81, 30, 255), (173, 20, 87, 255)), angle=25), "#FFC9A8",
    ),
    "midnight": Palette(
        "midnight", "Полночь", "#11142E", "#F1F4FF", "#5C6BC0",
        Gradient(((92, 107, 192, 255), (17, 20, 46, 255)), angle=45), "#C5CAE9",
    ),
    "terracotta": Palette(
        "terracotta", "Терракота", "#7A2E1F", "#FFF6F1", "#E2725B",
        Gradient(((226, 114, 91, 255), (150, 52, 32, 255)), angle=30), "#F5C6B8",
    ),
    "lavender": Palette(
        "lavender", "Лаванда", "#41306B", "#F7F3FF", "#9575CD",
        Gradient(((149, 117, 205, 255), (79, 58, 140, 255)), angle=40), "#D1C4E9",
    ),
    "matcha": Palette(
        "matcha", "Матча", "#2E4A22", "#F6FBEF", "#7CB342",
        Gradient(((139, 195, 74, 255), (74, 110, 52, 255)), angle=35), "#C5E1A5",
    ),
    "coffee": Palette(
        "coffee", "Кофе", "#2B1A12", "#FBF3EC", "#8D6E63",
        Gradient(((141, 110, 99, 255), (62, 39, 27, 255)), angle=30), "#D7CCC8",
    ),
    "frost": Palette(
        "frost", "Мороз", "#14424F", "#F0FAFF", "#4FC3F7",
        Gradient(((79, 195, 247, 255), (21, 101, 121, 255)), angle=35), "#B3E5FC",
    ),
    "autumn": Palette(
        "autumn", "Осень", "#4E2408", "#FFF8EE", "#FB8C00",
        Gradient(((244, 143, 50, 255), (230, 81, 0, 255), (141, 60, 10, 255)), angle=25), "#FFE0B2",
    ),
    "spring": Palette(
        "spring", "Весна", "#205B3A", "#F2FBF4", "#66BB6A",
        Gradient(((102, 187, 106, 255), (33, 105, 58, 255)), angle=35), "#C8E6C9",
    ),
    "graphite": Palette(
        "graphite", "Графит", "#15181D", "#F4F5F7", "#78909C",
        Gradient(((120, 144, 156, 255), (38, 50, 56, 255)), angle=45), "#CFD8DC",
    ),
}


PRESETS: dict[str, Preset] = {
    "gold_leaf": Preset("gold_leaf", "Золотой лист", "leaf", "leaf", "leaf", "gold", tags=("элегантный", "природа")),
    "red_halftone": Preset("red_halftone", "Красный halftone", "square", "dot", "circle", "red", tags=("как на фото", "контраст")),
    "blue_dots": Preset("blue_dots", "Синие точки", "square", "dot", "circle", "blue", tags=("как на фото", "чистый")),
    "purple_mosaic": Preset("purple_mosaic", "Фиолетовая мозаика", "rounded", "rounded", "rounded", "purple", tags=("как на фото", "мягкий")),
    "green_leaves": Preset("green_leaves", "Зелёные листья", "leaf", "leaf", "leaf", "green", tags=("как на фото", "эко")),
    "magenta": Preset("magenta", "Маджента", "square", "heart", "flower", "magenta", tags=("как на фото", "яркий")),
    "navy": Preset("navy", "Navy squares", "square", "square", "square", "navy", tags=("как на фото", "строгий")),
    "khaki": Preset("khaki", "Хаки", "shield", "pixel", "square", "khaki", tags=("как на фото", "милитари")),
    "orange": Preset("orange", "Оранжевый градиент", "rounded", "rounded", "rounded", "orange", tags=("как на фото", "тёплый")),
    "neon": Preset("neon", "Неон", "square", "diamond", "diamond", "neon", tags=("яркий", "техно")),
    "watercolor": Preset("watercolor", "Акварель", "flower", "dot", "flower", "watercolor", tags=("нежный", "арт")),
    "metal": Preset("metal", "Металл", "shield", "hexagon", "hexagon", "metal", tags=("строгий", "премиум")),
    "wood": Preset("wood", "Дерево", "square", "vbar", "square", "wood", tags=("эко", "тёплый")),
    "pastel": Preset("pastel", "Пастель", "heart", "heart", "flower", "pastel", tags=("нежный", "подарок")),
    "cat": Preset("cat", "Котик", "cat", "paw", "cat_eye", "pastel", tags=("животные", "милый")),
    "panda": Preset("panda", "Панда", "panda", "dot", "circle", "mono", tags=("животные", "милый")),
    "rocket": Preset("rocket", "Ракета", "rocket", "triangle", "star", "navy", tags=("символы", "запуск")),
    "gift": Preset("gift", "Подарок", "gift", "confetti", "flower", "red", tags=("праздник", "яркий")),
    "cosmic": Preset("cosmic", "Космос", "planet", "spark", "star", "midnight", tags=("космос", "яркий")),
    "forest": Preset("forest", "Лесная сказка", "tree", "flower", "leaf", "green", tags=("природа", "сказка")),
    "candy": Preset("candy", "Карамель", "heart", "heart", "heart", "berry", tags=("сладкий", "подарок")),
    "ocean": Preset("ocean", "Океан", "wave", "wave", "circle", "ocean", tags=("вода", "спокойный")),
    "retro": Preset("retro", "Ретро", "speech_bubble", "brick", "square", "sunset", tags=("ретро", "контраст")),
    "royal": Preset("royal", "Королевский", "crown", "plus", "octagon", "purple", tags=("статус", "премиум")),
    "sailor": Preset("sailor", "Морской", "anchor", "arch", "capsule", "ocean", tags=("море", "путешествие")),
    "safari": Preset("safari", "Сафари", "elephant", "paw", "circle", "terracotta", tags=("животные", "сафари")),
    "duck_lake": Preset("duck_lake", "Утиная заводь", "duck", "wave", "teardrop", "frost", tags=("животные", "вода")),
    "forest_glade": Preset("forest_glade", "Лесная поляна", "mushroom", "pebble", "leaf", "matcha", tags=("природа", "лес")),
    "rainbow_sky": Preset("rainbow_sky", "Радуга в небе", "rainbow", "cloud", "cloud", "spring", tags=("небо", "радость")),
    "deep_sea": Preset("deep_sea", "Морская глубина", "shark", "wave", "teardrop", "ocean", tags=("море", "хищник")),
    "mountain_air": Preset("mountain_air", "Горный воздух", "mountain", "bolt", "squircle", "frost", tags=("горы", "свежесть")),
    "spring_garden": Preset("spring_garden", "Весенний сад", "tulip", "flower", "flower", "lavender", tags=("цветы", "весна")),
    "hedgehog_home": Preset("hedgehog_home", "Ёжик", "hedgehog", "pebble", "circle", "coffee", tags=("животные", "уют")),
    "volcano": Preset("volcano", "Вулкан", "volcano", "bolt", "bolt", "autumn", tags=("сила", "огонь")),
    "koala": Preset("koala", "Коала", "koala", "dot", "circle", "lavender", tags=("животные", "милый")),
}


def get_palette(key: str) -> Palette:
    return PALETTES.get(key, PALETTES["mono"])


def get_preset(key: str) -> Preset:
    return PRESETS.get(key, PRESETS["blue_dots"])


def palette_keys() -> list[str]:
    return list(PALETTES)


def preset_keys() -> list[str]:
    return list(PRESETS)
