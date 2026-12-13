from myne.domain.text import normalize_text

_MATERIAL_TYPES = (
    ("suede", ("suede", "velour")),
    ("canvas", ("canvas",)),
    ("nylon", ("nylon",)),
    ("denim", ("denim",)),
    ("raffia", ("raffia",)),
    ("straw", ("straw",)),
    ("satin", ("satin",)),
    ("velvet", ("velvet",)),
    ("silk", ("silk",)),
    ("cotton", ("cotton",)),
    ("wool", ("wool",)),
    ("felt", ("felt",)),
    ("polyester", ("polyester",)),
    ("synthetic", ("synthetic", "faux leather", "vegan leather")),
    ("polyurethane", ("polyurethane", "pu leather")),
    ("vinyl", ("vinyl",)),
    ("pvc", ("pvc",)),
    (
        "leather",
        (
            "leather",
            "calf",
            "calfskin",
            "lambskin",
            "goatskin",
            "sheepskin",
            "togo",
            "epsom",
            "clemence",
            "swift",
            "saffiano",
            "caviar",
            "vachetta",
            "alligator",
            "crocodile",
            "ostrich",
            "python",
            "lizard",
            "snakeskin",
            "exotic skin",
        ),
    ),
)

_HARDWARE_TYPES = (
    ("rose gold", ("rose gold",)),
    ("gold", ("gold", "gilt")),
    ("silver", ("silver",)),
    ("palladium", ("palladium",)),
    ("platinum", ("platinum",)),
    ("brass", ("brass",)),
    ("ruthenium", ("ruthenium",)),
    ("gunmetal", ("gunmetal",)),
    ("chrome", ("chrome",)),
    ("nickel", ("nickel",)),
    ("metal", ("metal",)),
)


def _canonical_type(
    value: str | None, types: tuple[tuple[str, tuple[str, ...]], ...]
) -> str | None:
    if not isinstance(value, str):
        return None
    text = normalize_text(value)
    if not text:
        return None
    words = f" {text} "
    for canonical, aliases in types:
        if any(f" {normalize_text(alias)} " in words for alias in aliases):
            return canonical
    return None


def normalize_material(value: str | None) -> str | None:
    """Reduce a detailed material description to its material category."""
    return _canonical_type(value, _MATERIAL_TYPES)


def normalize_hardware(value: str | None) -> str | None:
    """Reduce a hardware description to the metal or finish name only."""
    return _canonical_type(value, _HARDWARE_TYPES)
