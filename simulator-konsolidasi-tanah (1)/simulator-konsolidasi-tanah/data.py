"""Konfigurasi warna dan parameter bawaan tiap jenis tanah."""

LIGHT_BLUE = "#DCEEFF"
SOFT_BLUE = "#B8D8F0"
MEDIUM_BLUE = "#5B9BD5"
BLUE = "#2878B8"
DARK_BLUE = "#174A72"
NAVY = "#102F4A"
WHITE = "#FFFFFF"
PALE_BLUE = "#F3F8FD"
STEEL_BLUE = "#789AB5"

SOIL_COLORS = {
    "Lempung": DARK_BLUE,
    "Pasir": BLUE,
    "Lanau": MEDIUM_BLUE,
    "Organik": STEEL_BLUE,
}

# Label tampilan -> kunci internal
SOIL_LABELS = {
    "Tanah Lempung (Clay)": "Lempung",
    "Tanah Pasir (Sand)": "Pasir",
    "Tanah Lanau (Silt)": "Lanau",
    "Tanah Organik (Organic Soil)": "Organik",
}

SOIL_DATA = {
    "Lempung": {"model": "Terzaghi 1D", "e0": 0.90, "Cc": 0.30, "Cv": 0.50,
                "Es": None, "nu": None, "Ca": 0.000},
    "Pasir": {"model": "Elastic Settlement 1D", "e0": 0.65, "Cc": None, "Cv": None,
              "Es": 20000.0, "nu": 0.30, "Ca": 0.000},
    "Lanau": {"model": "Terzaghi 1D", "e0": 0.80, "Cc": 0.20, "Cv": 1.50,
              "Es": None, "nu": None, "Ca": 0.000},
    "Organik": {"model": "Primary + Secondary", "e0": 1.50, "Cc": 0.50, "Cv": 0.15,
                "Es": None, "nu": None, "Ca": 0.04},
}
