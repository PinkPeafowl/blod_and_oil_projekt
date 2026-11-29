GRUNDEGENSKAPER = ("fys", "mot", "sty", "sto")

KARNA_KOSTNAD_PER_X = 700_000
KALIBRERING_GRANS = 100   # summan av alla justeringar måste ligga mellan -100 och +100

# Justering -> total kostnad från 0 (kolumnen "Total kostnad från 0" i dokumentet).
# Negativa värden är pengar tillbaka.
KALIBRERING_TOTALKOSTNAD = {
    -100: -2080, -90: -1720, -80: -1360, -70: -1000, -60: -720,
    -50: -440, -40: -280, -30: -200, -20: -120, -10: -40,
    0: 0,
    10: 50, 20: 100, 30: 190, 40: 280, 50: 370,
    60: 550, 70: 730, 80: 910, 90: 1260, 100: 1610,
    110: 1960, 120: 2660, 130: 3360, 140: 4060, 150: 4760,
    160: 6160, 170: 7560, 180: 8960, 190: 10360, 200: 13360,
}
MIN_JUSTERING = min(KALIBRERING_TOTALKOSTNAD)
MAX_JUSTERING = max(KALIBRERING_TOTALKOSTNAD)


class Chassikarna:
    """Chassi-kärnan: ett värde X ger 10*X i alla grundegenskaper,
    som sedan kan justeras upp och ner (kalibreras)."""

    def __init__(self, x: int = 1):
        self.set_x(x)
        self.justeringar = dict.fromkeys(GRUNDEGENSKAPER, 0)
        self.justeringar_kostnad = dict.fromkeys(GRUNDEGENSKAPER, 0)

    def set_x(self, x: int):
        if not isinstance(x, int) or x < 1:
            raise ValueError(f"X måste vara ett heltal på minst 1, fick {x!r}")
        self.x = x

    def justera(self, grundegenskap: str, justering: int):
        """Sätter justeringen för en grundegenskap. Summan får bli ogiltig
        (då är kärnan okalibrerad), men varje enskilt värde måste finnas i tabellen."""
        if grundegenskap not in GRUNDEGENSKAPER:
            raise ValueError(
                f"Okänd grundegenskap '{grundegenskap}'. Giltiga: {', '.join(GRUNDEGENSKAPER)}"
            )
        if justering not in KALIBRERING_TOTALKOSTNAD:
            raise ValueError(
                f"Justering {justering} finns inte i tabellen. "
                f"Använd steg om 10 mellan {MIN_JUSTERING} och {MAX_JUSTERING}."
            )
        self.justeringar_kostnad[grundegenskap] = KALIBRERING_TOTALKOSTNAD[justering]
        self.justeringar[grundegenskap] = justering

    def grundvarde(self) -> int:
        return 10 * self.x

    def varde(self, grundegenskap: str) -> int:
        return self.grundvarde() + self.justeringar[grundegenskap]

    def justeringssumma(self) -> int:
        return sum(self.justeringar.values())

    def justeringskostnad(self) -> int:
        return sum(KALIBRERING_TOTALKOSTNAD[j] for j in self.justeringar.values())
        
    def ar_kalibrerad(self) -> bool:
        self.kalibreringssumma = self.justeringskostnad()
        self.kalibrerad = -KALIBRERING_GRANS <= self.justeringskostnad() <= KALIBRERING_GRANS
