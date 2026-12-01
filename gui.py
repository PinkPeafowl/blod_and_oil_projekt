import tkinter as tk
import customtkinter as ctk
 
from enum import Enum
 
from mech import Omrade, Belastad, Enhet, Segment, SegmentAdress, BalklegeTyngd, BenTyper, SegmentKlass, SegmentInkorporering
from chassikerna import KALIBRERING_TOTALKOSTNAD, MIN_JUSTERING, MAX_JUSTERING, KALIBRERING_GRANS
from garage import ForvarTyp, BALKLEGE_KOSTNAD, LEDSERVO_KOSTNAD, MANIPULATOR_KOSTNAD
from foremal_fabrik import VAPEN_MALLAR, SYSTEM_MALLAR, PANSAR_MALLAR
from CTkTable import CTkTable
 
# ---------------------------------------------------------------------------
# Konfiguration
# ---------------------------------------------------------------------------
 
ctk.set_appearance_mode("system")
ctk.set_default_color_theme("blue")
 
 
OMRADE_NAMN = {
    Omrade.FRAMSIDA: "Framsida",
    Omrade.BAKSIDA: "Baksida",
    Omrade.HOGER_SIDA: "Höger sida",
    Omrade.VENSTER_SIDA: "Vänster sida",
}
 
OMRADE_FORKORTNING = {
    Omrade.FRAMSIDA: "F",
    Omrade.BAKSIDA: "B",
    Omrade.HOGER_SIDA: "H",
    Omrade.VENSTER_SIDA: "V",
}
 
LAYOUT = {
    Omrade.FRAMSIDA: (0, 0),
    Omrade.BAKSIDA: (0, 1),
    Omrade.HOGER_SIDA: (1, 0),
    Omrade.VENSTER_SIDA: (1, 1),
}
 
 
# ---------------------------------------------------------------------------
# Ren logik (ingen GUI-kod, lätt att testa)
# ---------------------------------------------------------------------------
 
def _signatur(enhet):
    """Två enheter med samma signatur räknas som samma sak."""
    return (
        enhet.namn,
        tuple((d.namn, d.rvk, d.rve) for d in enhet.segment),
        tuple(enhet.roterbar),
    )
 
 
def gruppera(enheter):
    """Slår ihop intilliggande identiska enheter."""
    grupper = []
    for enhet in enheter:
        if grupper and _signatur(grupper[-1][0]) == _signatur(enhet):
            grupper[-1][1] += 1
        else:
            grupper.append([enhet, 1])
    return [(enhet, antal) for enhet, antal in grupper]
 
 
def roterbar_text(roterbar):
    if not roterbar:
        return ""
    forkortningar = [OMRADE_FORKORTNING.get(o, str(o)) for o in roterbar]
    unika = list(dict.fromkeys(forkortningar))
    return f"[Roterbar {', '.join(unika)}]"
 
 
def enhet_rubrik(enhet):
    namn = enhet.namn[:1].upper() + enhet.namn[1:]
    rubrik = namn #f"{antal}x {namn}" if antal > 1 else namn
    rot = roterbar_text(enhet.roterbar)
    return f"{rubrik}   {rot}" if rot else rubrik
 
 
FORVAR_NAMN = {
    ForvarTyp.VAPEN: "Vapen",
    ForvarTyp.SYSTEM: "System",
    ForvarTyp.PANSAR: "Pansar",
}
 
 
def formatera_pengar(belopp):
    """1725000 -> '1 725 000'."""
    return f"{round(belopp):,}".replace(",", "\u00a0")
 
 
def gruppera_foremal(foremal):
    """Slår ihop föremål med samma namn och kostnad, med bibehållen ordning.
    Returnerar (föremål, antal, index) där index är gruppens första plats i
    förvarslistan, alltså det index garaget förväntar sig."""
    grupper = {}
    for index, foremal_i in enumerate(foremal):
        nyckel = (foremal_i.namn, foremal_i.kostnad)
        if nyckel in grupper:
            grupper[nyckel][1] += 1
        else:
            grupper[nyckel] = [foremal_i, 1, index]
    return [(foremal_i, antal, index) for foremal_i, antal, index in grupper.values()]
 
 
def _rader_fran_mallar(mallar):
    return [
        (foremal_id, mall["namn"], mall["otymplighet"], mall["kostnad"], mall["tyngd"])
        for foremal_id, mall in mallar.items()
    ]
 
 
def _pansar_rader(mallar):
    """Pansarmallarna ligger på två nivåer: PANSAR_MALLAR[pansartyp][tjocklek].
    Id:t för en rad blir (pansartyp, tjocklek), precis vad kop_pansar tar emot."""
    rader = []
    for pansartyp, tjocklekar in mallar.items():
        poster = tjocklekar.items() if isinstance(tjocklekar, dict) else enumerate(tjocklekar)
        for tjocklek, mall in poster:
            rader.append(((pansartyp, tjocklek), mall["namn"], mall["otymplighet"], mall["kostnad"], None))
    return rader
 
 
def butik_rader(typ):
    """Raderna butiken visar för en förvarstyp: [(id, namn, otymplighet, kostnad)]."""
    if typ == ForvarTyp.VAPEN:
        return _rader_fran_mallar(VAPEN_MALLAR)
    if typ == ForvarTyp.SYSTEM:
        return _rader_fran_mallar(SYSTEM_MALLAR)
    if typ == ForvarTyp.PANSAR:
        return _pansar_rader(PANSAR_MALLAR)
    raise ValueError(f"Okänd förvarstyp: {typ}")
 
 
class VerkstadTyp(Enum):
    BALKLEGE = 1
    MANIPULATOR = 2
    LEDSERVO = 3
    ARM = 4
    BEN = 5
    AMMOFORVAR = 6
    HOLSTER = 7
 
 
TYNGDER = (BalklegeTyngd.LETT, BalklegeTyngd.MEDIUM, BalklegeTyngd.TUNG)
TYNGD_NAMN = {
    BalklegeTyngd.LETT: "Lätt",
    BalklegeTyngd.MEDIUM: "Medium",
    BalklegeTyngd.TUNG: "Tung",
}
VERKSTAD_TEXT = {
    VerkstadTyp.BALKLEGE: "balkläge",
    VerkstadTyp.MANIPULATOR: "manipulator",
    VerkstadTyp.LEDSERVO: "ledservo",
    VerkstadTyp.ARM: "arm",
}
KRAVER_ROTATION = (VerkstadTyp.LEDSERVO, VerkstadTyp.ARM)
 
 
def komponentnamn(typ, tyngd):
    """'Medium ledservo', 'Tungt balkläge' (balkläge är ett ett-ord)."""
    tyngd_text = TYNGD_NAMN[tyngd]
    
    if typ == VerkstadTyp.AMMOFORVAR:
        return f"ammoförvar"
 
    elif typ == VerkstadTyp.HOLSTER:
        return f"hålster"
 
    if typ == VerkstadTyp.BALKLEGE and tyngd == BalklegeTyngd.TUNG:
        tyngd_text = "Tungt"
    return f"{tyngd_text} {VERKSTAD_TEXT[typ]}"
 
 
def verkstad_kostnad(typ, tyngd):
    """Samma kostnader som garagets kop_*-metoder drar. En arm är balkläge + ledservo + manipulator."""
    if typ == VerkstadTyp.BALKLEGE:
        return BALKLEGE_KOSTNAD[tyngd]
    if typ == VerkstadTyp.MANIPULATOR:
        return MANIPULATOR_KOSTNAD[tyngd]
    if typ == VerkstadTyp.LEDSERVO:
        return LEDSERVO_KOSTNAD[tyngd]
    if typ == VerkstadTyp.ARM:
        return BALKLEGE_KOSTNAD[tyngd] + LEDSERVO_KOSTNAD[tyngd] + MANIPULATOR_KOSTNAD[tyngd]
    if typ == VerkstadTyp.AMMOFORVAR or VerkstadTyp.HOLSTER:
        return 0
    raise ValueError(f"Okänd verkstadstyp: {typ}")
 
 
def bygg_verkstadsatgard(garage, typ, tyngd, roterbart_omrade=None):
    """Returnerar (beskrivning, utfor). utfor(segment_adress) köper och placerar komponenten."""
    beskrivning = f"Köp {komponentnamn(typ, tyngd).lower()}"
    if typ in KRAVER_ROTATION and roterbart_omrade is not None:
        beskrivning += f", roterbar mot {OMRADE_NAMN[roterbart_omrade].lower()}"
 
    if typ == VerkstadTyp.BALKLEGE:
        def utfor(adress):
            return garage.kop_balklege(tyngd, adress)
    elif typ == VerkstadTyp.MANIPULATOR:
        def utfor(adress):
            return garage.kop_manipulator(tyngd, adress)
    elif typ == VerkstadTyp.LEDSERVO:
        def utfor(adress):
            return garage.kop_ledservo(tyngd, roterbart_omrade, adress)
    elif typ == VerkstadTyp.ARM:
        def utfor(adress):
            return garage.kop_arm(tyngd, roterbart_omrade, adress)
    elif typ == VerkstadTyp.AMMOFORVAR:
        def utfor(adress):
            return garage.legg_till_ammunitionsforvar(adress)
    elif typ == VerkstadTyp.HOLSTER:
        def utfor(adress):
            return garage.legg_till_holster(adress)
    else:
        raise ValueError(f"Okänd verkstadstyp: {typ}")
    return beskrivning, utfor
 
 
GRUNDEGENSKAPER = (
    ("FYS", "fys"),
    ("MOT", "mot"),
    ("STY", "sty"),
    ("STO", "sto"),
)
 
SUBEGENSKAPER = (
    ("Hälsa", "helsa"),
    ("Tålighetströskel", "talighetstroskel"),
    ("Förflyttning", "forflyttning"),
    ("Koordination", "koordination"),
)
 
SUB_RUBRIKER = [rubrik for rubrik, _ in SUBEGENSKAPER]
OVRIGT_RUBRIKER = ["Kostnad", "Chassi-kärnvärde", "Kalibrerad", "Kalibreringsumma", "Legitim"]
VERKLIGHET_RUBRIKER = ["Längd", "Vikt", "Hastighet"]
BARFORMAGA_RUBRIKER = [
    "i inventarium",
    "belastning",
    "ej belastad",
    "någolunda belastad",
    "tungt belastad",
    "outhärdligt belastad",
]
FA_RUBRIKER = [
    "pigg",
    "utvilad",
    "trött",
    "utmattad",
    "slut",
    "medvetslös",
]
 
SAKNAS = "–"
 
 
def hamta_varde(mech, attribut):
    """Läser ett attribut eller anropar en metod utan argument."""
    varde = getattr(mech, attribut, None)
    if callable(varde):
        varde = varde()
    return SAKNAS if varde is None else varde
 
 
def mechblad_data(mech):
    """Samlar värdena som visas i mechbladet."""
    grund = [
        (rubrik, hamta_varde(mech, attribut))
        for rubrik, attribut in GRUNDEGENSKAPER
    ]
 
    sub = [
        (rubrik, hamta_varde(mech, attribut))
        for rubrik, attribut in SUBEGENSKAPER
    ]
 
    kostnad = hamta_varde(mech, "kostnad")
    if isinstance(kostnad, (int, float)):
        kostnad = formatera_pengar(kostnad)
 
    karna = getattr(mech, "karna", None)

    if isinstance(karna.kalibrerad, bool):
        _kalibrerad = "Ja" if karna.kalibrerad else "Nej"

    legitim = hamta_varde(mech, "legetim_mech")
    if isinstance(legitim, bool):
        legitim = "Ja" if legitim else "Nej"
    
    lengd = getattr(mech, "lengd", None)
    vikt = getattr(mech, "vikt", None)
    hastighet = getattr(mech, "hastighet", None)

    verklighet = [
        ("Längd", lengd),
        ("Vikt", vikt),
        ("Hastighet", hastighet),
    ]

    ovrigt = [
        ("Kostnad", kostnad),
        ("Chassi-kärnvärde", SAKNAS if karna is None else karna.x),
        ("Kalibrerad", SAKNAS if karna.kalibrerad is None else _kalibrerad),
        ("Kalibreringsumma", SAKNAS if karna.kalibreringssumma is None else f"|{karna.kalibreringssumma}| <= {KALIBRERING_GRANS}"),
        ("Legitim", SAKNAS if legitim is None else legitim),
    ]
 
    inventarium = mech.inventarium
    i_inventarium = inventarium.i_inventarium
    kolumner = inventarium.kolumner
    belastning = inventarium.belastad
 
    barformaga = [
        ("i inventarium", i_inventarium),
        ("belastning", belastning.value),
        ("ej belastad", kolumner[Belastad.EJ_BELASTAD]),
        ("någolunda belastad", kolumner[Belastad.NAGOLUNDA_BELASTAD]),
        ("tungt belastad", kolumner[Belastad.TUNGT_BELASTAD]),
        ("outhärdligt belastad", kolumner[Belastad.OUTHERDLIGT_BELASTAD]),
    ]
 
    fa = mech.fa
    fysisk_anstrangning = [
        ("pigg", fa.pigg),
        ("utvilad", fa.utvilad),
        ("trött", fa.trott),
        ("utmattad", fa.utmattad),
        ("slut", fa.slut),
        ("medvetslös", fa.medvetslos),
    ]
 
    return {
        "namn": mech.name,
        "grund": grund,
        "sub": sub,
        "ovrigt": ovrigt,
        "verklighet": verklighet,
        "berformaga": barformaga,
        "fa": fysisk_anstrangning,
    }
 
 
# ---------------------------------------------------------------------------
# Gemensamma GUI-hjälpare
# ---------------------------------------------------------------------------
 
def skapa_sektionsram(master, titel, *, padding=10):
    """Ersätter ttk.LabelFrame med en CTkFrame och en rubrik."""
    ram = ctk.CTkFrame(master, corner_radius=10)
    ram.grid_columnconfigure(0, weight=1)
 
    rubrik = ctk.CTkLabel(
        ram,
        text=titel,
        font=ctk.CTkFont(size=14, weight="bold"),
        anchor="w",
    )
    rubrik.grid(
        row=0,
        column=0,
        sticky="ew",
        padx=padding,
        pady=(padding, 6),
    )
 
    innehall = ctk.CTkFrame(ram, fg_color="transparent")
    innehall.grid(
        row=1,
        column=0,
        sticky="nsew",
        padx=padding,
        pady=(0, padding),
    )
    ram.grid_rowconfigure(1, weight=1)
 
    return ram, innehall
 
 
def skapa_varde_rad(master, rubrik, varde, *, rad, bredd=190):
    """Skapar en enkel etikett/värde-rad."""
    ctk.CTkLabel(
        master,
        text=str(rubrik),
        anchor="w",
        width=bredd,
    ).grid(row=rad, column=0, sticky="w", padx=(0, 12), pady=3)
 
    ctk.CTkLabel(
        master,
        text=str(varde),
        font=ctk.CTkFont(weight="bold"),
        anchor="w",
    ).grid(row=rad, column=1, sticky="w", pady=3)
 
 
# ---------------------------------------------------------------------------
# Kroppsdelar
# ---------------------------------------------------------------------------
 
class KroppsdelsVy(ctk.CTkFrame):
    """Fyra paneler (en per enhetsområde) med enheter och segment."""
 
    def __init__(self, master, klicka_segment, enhetslista=None):
        super().__init__(master, corner_radius=0)
        self.grid_columnconfigure((0, 1), weight=1, uniform="kroppskolumn")
        self.grid_rowconfigure((0, 1), weight=1, uniform="kroppsrad")
 
        self._klicka_segment = klicka_segment
 
        self.paneler = {}
 
        for omrade, (rad, kolumn) in LAYOUT.items():
            panel, innehall = skapa_sektionsram(
                self,
                OMRADE_NAMN[omrade],
                padding=8,
            )
            panel.grid(
                row=rad,
                column=kolumn,
                sticky="nsew",
                padx=6,
                pady=6,
            )
 
            # Varje område kan innehålla många enheter.
            lista = ctk.CTkScrollableFrame(
                innehall,
                height=220,
                corner_radius=6,
            )
            lista.pack(fill="both", expand=True)
            self.paneler[omrade] = lista
 
        if enhetslista is not None:
            self.uppdatera(enhetslista)
 
    def uppdatera(self, enhetslista):
        for omrade, lista in self.paneler.items():
            for widget in lista.winfo_children():
                widget.destroy()
 
            #grupper = gruppera(enhetslista.omraden[omrade])
 
            if not enhetslista.omraden[omrade]:
                ctk.CTkLabel(
                    lista,
                    text="Inga enheter",
                    text_color="gray",
                ).pack(anchor="w", padx=6, pady=6)
 
            for enhet_index, enhet in enumerate(enhetslista.omraden[omrade]):
                enhetsram = ctk.CTkFrame(lista, corner_radius=7)
                enhetsram.pack(fill="x", padx=3, pady=4)
 
                ctk.CTkLabel(
                    enhetsram,
                    text=enhet_rubrik(enhet),
                    font=ctk.CTkFont(weight="bold"),
                    anchor="w"
                ).pack(fill="x")
 
                table = CTkTable(master=enhetsram, row=1, column=3, values=[[f"Segment", f"RVK", f"RVE"]], corner_radius=0)
 
                for segment_index, segment in enumerate(enhet.segment):
                    segmentrad = ctk.CTkFrame(
                        enhetsram,
                        fg_color="transparent",
                    )
                    segmentrad.pack(fill="x", padx=12, pady=1)
 
                    ctk.CTkButton(
                        segmentrad,
                        text=segment.namn,
                        anchor="w",
                        fg_color="transparent",
                        command=lambda o =omrade, e = enhet_index, s = segment_index : self._klicka_segment(SegmentAdress(o, e, s))
                    ).pack(side="left", fill="x", expand=True)

                    if segment.era:
                        text = f"RVK: *{segment.rvk}   RVE: *{segment.rve}"
                    else:
                        text = f"RVK: {segment.rvk}   RVE: {segment.rve}"
                    ctk.CTkLabel(
                        segmentrad,
                        text=text,
                        text_color=("gray35", "gray75"),
                    ).pack(side="right", padx=(8, 2))
 
                ctk.CTkFrame(
                    enhetsram,
                    height=3,
                    fg_color="transparent",
                ).pack()
 
            # Adress efter sista enheten, för komponenter som skapar en ny enhet.
            ctk.CTkButton(
                lista,
                text="+ Ny enhet här",
                anchor="w",
                fg_color="transparent",
                text_color=("gray35", "gray75"),
                command=lambda o=omrade, n=len(enhetslista.omraden[omrade]): self._klicka_segment(
                    SegmentAdress(o, n, 0)
                ),
            ).pack(fill="x", padx=3, pady=(2, 6))
 
 
 
# ---------------------------------------------------------------------------
# Förvar
# ---------------------------------------------------------------------------
 
class ForvarVy(ctk.CTkFrame):
    """Pengar överst och en scrollbar lista per förvarstyp."""
 
    def __init__(self, master, klicka_foremal_callback):
        super().__init__(master, corner_radius=0)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self._klicka_foremal_callback = klicka_foremal_callback
 
        self._pengar = tk.StringVar(value="")
 
        pengar_panel, pengar_innehall = skapa_sektionsram(
            self,
            "Pengar",
            padding=10,
        )
        pengar_panel.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=6,
            pady=6,
        )
 
        ctk.CTkLabel(
            pengar_innehall,
            textvariable=self._pengar,
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w",
        ).pack(fill="x")
 
        self.tradvyer = {}
        self._forvarspaneler = {}
 
        for rad, typ in enumerate(ForvarTyp, start=1):
            panel, innehall = skapa_sektionsram(
                self,
                f"Förvar: {FORVAR_NAMN[typ]}",
                padding=8,
            )
            panel.grid(
                row=rad,
                column=0,
                sticky="nsew",
                padx=6,
                pady=5,
            )
            self.grid_rowconfigure(rad, weight=1)
 
            lista = ctk.CTkScrollableFrame(
                innehall,
                height=125,
                corner_radius=6,
            )
            lista.pack(fill="both", expand=True)
 
            self.tradvyer[typ] = lista
            self._forvarspaneler[typ] = lista
 
    def uppdatera(self, forvar, pengar):
        self._pengar.set(formatera_pengar(pengar))
 
        for typ, lista in self.tradvyer.items():
            for widget in lista.winfo_children():
                widget.destroy()
 
            grupper = gruppera_foremal(forvar.get(typ, []))
 
            if not grupper:
                ctk.CTkLabel(
                    lista,
                    text="Tomt",
                    text_color="gray",
                ).pack(anchor="w", padx=6, pady=5)
                continue
 
            for foremal, antal, index in grupper:
                namn = (
                    f"{antal}x {foremal.namn}"
                    if antal > 1
                    else foremal.namn
                )
                rad = ctk.CTkFrame(lista, fg_color="transparent")
                rad.pack(fill="x", padx=4, pady=3)
 
                ctk.CTkButton(
                    rad,
                    text=namn,
                    anchor="w",
                    fg_color="transparent",
                    corner_radius=0,
                    command= lambda ft = typ, i = index : self._klicka_foremal_callback(ft, i)
                ).pack(side="left", fill="x", expand=True)
 
                ctk.CTkLabel(
                    rad,
                    text=formatera_pengar(foremal.kostnad),
                    font=ctk.CTkFont(weight="bold"),
                ).pack(side="right", padx=6)
        
 
# ---------------------------------------------------------------------------
# Mechblad
# ---------------------------------------------------------------------------
 
class MechbladVy(ctk.CTkFrame):
    """Mechens egenskaper i en vertikalt scrollbar yta."""
 
    def __init__(self, master, kernverde_callback, justera_callback):
        super().__init__(master, corner_radius=0)
 
        self._kernverde_callback = kernverde_callback
        self._justera_callback = justera_callback
        self._justeringar = {}
        self._minskningsknappar = {}
        self._okningsknappar = {}
 
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
 
        self._fet = ctk.CTkFont(weight="bold")
        self._stor = ctk.CTkFont(size=20, weight="bold")
        self._var = {}
        self._namn = tk.StringVar(value="")
 
        # Den scrollbara ytan innehåller samtliga sektioner.
        self.innehall = ctk.CTkScrollableFrame(
            self,
            orientation="vertical",
            corner_radius=0,
        )
        self.innehall.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=0,
            pady=0,
        )
        self.innehall.grid_columnconfigure(0, weight=1)
 
        ctk.CTkLabel(
            self.innehall,
            textvariable=self._namn,
            font=self._stor,
            anchor="w",
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=12,
            pady=(12, 4),
        )
        self._skapa_grundegenskaper(row=1)
        self._skapa_radruta("Subegenskaper", SUB_RUBRIKER, row=2)
        self._skapa_radruta("Övrigt", OVRIGT_RUBRIKER, row=3)
        self._skapa_radruta("Verklighet", VERKLIGHET_RUBRIKER, row=4)
        self._skapa_radruta(
            "Bärförmåga",
            BARFORMAGA_RUBRIKER,
            row=5,
        )
        self._skapa_radruta(
            "Fysisk ansträngning",
            FA_RUBRIKER,
            row=6,
        )

    def _skapa_grundegenskaper(self, row):
        ram, innehall = skapa_sektionsram(
            self.innehall,
            "Grundegenskaper",
            padding=10,
        )
        ram.grid(
            row=row,
            column=0,
            sticky="ew",
            padx=8,
            pady=(8, 5),
        )
        kernvarde = ctk.CTkLabel(
                innehall,
                text="kärnvärde",
                font=self._fet,
            ).grid(row=1, column=0, padx=8, pady=(2, 4))
        
        plus_kernverde = ctk.CTkButton(
                innehall,
                text="+",
                width=70,
                height=28,
                command=lambda s = 1: self._kernverde_callback(s),
            ).grid(row=2, column=0, padx=8, pady=(2, 10))
        
        minus_kernverde = ctk.CTkButton(
                innehall,
                text="-",
                width=70,
                height=28,
                command=lambda s = -1: self._kernverde_callback(s),
            ).grid(row=2, column=1, padx=8, pady=(2, 10))

        for kolumn, (rubrik, attribut) in enumerate(GRUNDEGENSKAPER):
            innehall.grid_columnconfigure(kolumn, weight=1, uniform="grund")

            ctk.CTkLabel(
                innehall,
                text=rubrik,
                font=self._fet,
            ).grid(row=3, column=kolumn, padx=8, pady=(2, 4))
            
            plus = ctk.CTkButton(
                innehall,
                text="+10",
                width=70,
                height=28,
                command=lambda a=attribut: self._andra_justering(a, 10),
            )
            plus.grid(row=4, column=kolumn, padx=8, pady=(2, 0))
            self._okningsknappar[attribut] = plus


            var = tk.StringVar(value="")
            ctk.CTkLabel(
                innehall,
                textvariable=var,
                font=self._stor,
            ).grid(row=5, column=kolumn, padx=8, pady=(0, 2))
            self._var[rubrik] = var

            justeringsvar = tk.StringVar(value="Justering: 0")
            ctk.CTkLabel(
                innehall,
                textvariable=justeringsvar,
                font=ctk.CTkFont(size=12),
            ).grid(row=6, column=kolumn, padx=8, pady=(0, 2))
            self._justeringar[attribut] = justeringsvar


            minus = ctk.CTkButton(
                innehall,
                text="−10",
                width=70,
                height=28,
                command=lambda a=attribut: self._andra_justering(a, -10),
            )
            minus.grid(row=7, column=kolumn, padx=8, pady=(0, 2))
            self._minskningsknappar[attribut] = minus
            
    def _andra_justering(self, grundegenskap, steg):
        mech = getattr(self, "_mech", None)
        if mech is None:
            return

        nuvarande = mech.karna.justeringar[grundegenskap]
        ny = nuvarande + steg
        if ny not in KALIBRERING_TOTALKOSTNAD:
            return

        self._justera_callback(grundegenskap, ny)

    def _skapa_radruta(self, titel, rubriker, row):
        ram, innehall = skapa_sektionsram(
            self.innehall,
            titel,
            padding=10,
        )
        ram.grid(
            row=row,
            column=0,
            sticky="ew",
            padx=8,
            pady=5,
        )
        innehall.grid_columnconfigure(1, weight=1)

        for rad, rubrik in enumerate(rubriker):
            var = tk.StringVar(value="")

            ctk.CTkLabel(
                innehall,
                text=rubrik,
                anchor="w",
            ).grid(
                row=rad,
                column=0,
                sticky="w",
                padx=(2, 24),
                pady=3,
            )

            ctk.CTkLabel(
                innehall,
                textvariable=var,
                font=self._fet,
                anchor="w",
            ).grid(
                row=rad,
                column=1,
                sticky="w",
                pady=3,
            )

            self._var[rubrik] = var

    def uppdatera(self, mech):
        data = mechblad_data(mech)
        self._mech = mech
        self._namn.set(data["namn"])

        for lista in (
            data["grund"],
            data["sub"],
            data["ovrigt"],
            data["verklighet"],
            data["berformaga"],
            data["fa"],
        ):
            for rubrik, varde in lista:
                self._var[rubrik].set(str(varde))

        for attribut, justeringsvar in self._justeringar.items():
            justering = mech.karna.justeringar[attribut]
            justering_kostnad = mech.karna.justeringar_kostnad[attribut]
            justeringsvar.set(f"Justering: {justering_kostnad:+d}")

            self._minskningsknappar[attribut].configure(
                state="normal" if justering > MIN_JUSTERING else "disabled"
            )
            self._okningsknappar[attribut].configure(
                state="normal" if justering < MAX_JUSTERING else "disabled"
            )
 
 
# ---------------------------------------------------------------------------
# Butik
# ---------------------------------------------------------------------------
 
class ButikVy(ctk.CTkFrame):
    """Välj Vapen, System eller Pansar och köp ur listan.
    Listorna byggs första gången du väljer kategorin."""
 
    KATEGORIER = {
        "Vapen": ForvarTyp.VAPEN,
        "System": ForvarTyp.SYSTEM,
        "Pansar": ForvarTyp.PANSAR,
    }
 
    def __init__(self, master, kop_callback):
        super().__init__(master, corner_radius=0)
        self._kop_callback = kop_callback  # anropas som kop_callback(typ, foremal_id)
        self._pengar = 0
        self._listor = {}       # ForvarTyp -> CTkScrollableFrame
        self._kopknappar = {}   # ForvarTyp -> [(knapp, kostnad)]
        self._fet = ctk.CTkFont(weight="bold")
 
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
 
        self._val = ctk.CTkSegmentedButton(
            self,
            values=list(self.KATEGORIER),
            command=self._visa,
        )
        self._val.grid(row=0, column=0, sticky="w", padx=8, pady=(8, 4))
 
        ram, self._innehall = skapa_sektionsram(self, "Butik", padding=8)
        ram.grid(row=1, column=0, sticky="nsew", padx=8, pady=(4, 8))
        self._innehall.grid_columnconfigure(0, weight=1)
        self._innehall.grid_rowconfigure(0, weight=1)
 
        self._hint = ctk.CTkLabel(
            self._innehall,
            text="Välj Vapen, System eller Pansar för att se vad som finns att köpa.",
            text_color="gray",
        )
        self._hint.grid(row=0, column=0)
 
    def _visa(self, namn):
        typ = self.KATEGORIER[namn]
        self._hint.grid_remove()
        for lista in self._listor.values():
            lista.grid_remove()
        if typ not in self._listor:
            self._listor[typ] = self._bygg_lista(typ)
        self._listor[typ].grid(row=0, column=0, sticky="nsew")
 
    def _bygg_lista(self, typ):
        lista = ctk.CTkScrollableFrame(self._innehall, corner_radius=6)
        lista.grid_columnconfigure(0, weight=1)
 
        for kolumn, rubrik in enumerate(("Namn", "Otymplighet", "Pris", "Tyngd")):
            ctk.CTkLabel(
                lista,
                text=rubrik,
                font=self._fet,
                anchor="w" if kolumn == 0 else "e",
                width=0 if kolumn == 0 else 100,
            ).grid(row=0, column=kolumn, sticky="ew", padx=8, pady=(2, 6))
 
        knappar = []
        for rad, (foremal_id, namn, otymplighet, kostnad, tyngd) in enumerate(butik_rader(typ), start=1):
            ctk.CTkLabel(lista, text=namn, anchor="w").grid(
                row=rad, column=0, sticky="ew", padx=8, pady=2)
            ctk.CTkLabel(lista, text=str(otymplighet), anchor="e", width=100).grid(
                row=rad, column=1, sticky="e", padx=8, pady=2)
            ctk.CTkLabel(lista, text=formatera_pengar(kostnad), anchor="e", width=100,
                         font=self._fet).grid(row=rad, column=2, sticky="e", padx=8, pady=2)
            if tyngd != None:
                ctk.CTkLabel(lista, text=tyngd, anchor="e", width=100, font=self._fet).grid(
                    row=rad, column=3, sticky="e", padx=8, pady=2)
                
            knapp = ctk.CTkButton(
                lista,
                text="Köp",
                width=60,
                command=lambda t=typ, i=foremal_id, k=kostnad: self._kop(t, i, k),
            )
            knapp.grid(row=rad, column=4, padx=(8, 4), pady=2)
            knappar.append((knapp, kostnad))
 
        self._kopknappar[typ] = knappar
        return lista
 
    def _kop(self, typ, foremal_id, kostnad):
        self._kop_callback(typ, foremal_id)
 
 
# ---------------------------------------------------------------------------
# Verkstad
# ---------------------------------------------------------------------------
 
class VerkstadVy(ctk.CTkFrame):
    """Balklägen, manipulatorer, ledservon och armar.
    Välj typ och tyngd, klicka 'Välj plats' och klicka sedan på platsen i Kroppsdelar."""
 
    TYPER = {
        "Balkläge": VerkstadTyp.BALKLEGE,
        "Manipulator": VerkstadTyp.MANIPULATOR,
        "Ledservo": VerkstadTyp.LEDSERVO,
        "Arm": VerkstadTyp.ARM,
        "Ben" : VerkstadTyp.BEN,
        "Ammoförvar" : VerkstadTyp.AMMOFORVAR,
        "Hölster" : VerkstadTyp.HOLSTER
    }
 
    def __init__(self, master, valj_callback, ben_callback):

        # TODO horrible fucking code, jesus, fixa
        
        super().__init__(master, corner_radius=0)
        self._valj_callback = valj_callback  # valj_callback(typ, tyngd, roterbart_omrade)
        self._ben_callback = ben_callback
        self._typ = None
        self._fet = ctk.CTkFont(weight="bold")
 
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
 
        self._val = ctk.CTkSegmentedButton(self, values=list(self.TYPER), command=self._visa)
        self._val.grid(row=0, column=0, sticky="w", padx=8, pady=(8, 4))
 
        ram, innehall = skapa_sektionsram(self, "Verkstad", padding=8)
        ram.grid(row=1, column=0, sticky="nsew", padx=8, pady=(4, 8))
        innehall.grid_columnconfigure(0, weight=1)
 
        self._hint = ctk.CTkLabel(
            innehall,
            text=(
                "Välj vad du vill bygga. Efter 'Välj plats' hoppar vyn till Kroppsdelar: klicka "
                "på ett segment, eller på '+ Ny enhet här' för att bygga sist i ett område."
            ),
            text_color="gray",
            justify="left",
            wraplength=520,
        )
        self._hint.grid(row=0, column=0, sticky="w")
 
        # Roterbart område, bara för ledservo och arm.
        self._rotation = ctk.CTkFrame(innehall, fg_color="transparent")
        ctk.CTkLabel(self._rotation, text="Roterbar mot:").pack(side="left", padx=(0, 8))
        self._rotation_val = ctk.CTkSegmentedButton(
            self._rotation, values=[OMRADE_NAMN[o] for o in Omrade])
        self._rotation_val.set(OMRADE_NAMN[Omrade.FRAMSIDA])
        self._rotation_val.pack(side="left")
        self._rotation.grid(row=1, column=0, sticky="w", pady=(10, 4))
        self._rotation.grid_remove()
 
        # En rad per tyngd. Texten sätts när du väljer typ.
        self._rader = ctk.CTkFrame(innehall, fg_color="transparent")
        self._rader.grid_columnconfigure(0, weight=1)
        self._rader_ben = ctk.CTkFrame(innehall, fg_color="transparent")
        self._rader_ben.grid_columnconfigure(0, weight=1)
 
        self._rad_ammoforvar = ctk.CTkFrame(innehall, fg_color="transparent")
        self._rad_ammoforvar.grid_columnconfigure(0, weight=1)
 
        self._rad_holster = ctk.CTkFrame(innehall, fg_color="transparent")
        self._rad_holster.grid_columnconfigure(0, weight=1)
        
        self._namn = {}
        self._pris = {}
 
        self._namn[VerkstadTyp.AMMOFORVAR] = ctk.CTkLabel(self._rad_ammoforvar, text="", anchor="w")
        self._namn[VerkstadTyp.AMMOFORVAR].grid(row=0, column=0, sticky="ew", padx=8, pady=4)
        ctk.CTkButton(
            self._rad_ammoforvar,
            text="Välj segment",
            width=90,
            command=lambda t=BalklegeTyngd.LETT: self._valj(t),
        ).grid(row=0, column=2, padx=(8, 4), pady=4)
        self._rad_ammoforvar.grid(row=2, column=0, sticky="ew", pady=(6, 0))
        self._rad_ammoforvar.grid_remove()
 
        self._namn[VerkstadTyp.HOLSTER] = ctk.CTkLabel(self._rad_holster, text="", anchor="w")
        self._namn[VerkstadTyp.HOLSTER].grid(row=0, column=0, sticky="ew", padx=8, pady=4)
        ctk.CTkButton(
            self._rad_holster,
            text="Välj segment",
            width=90,
            command=lambda t=BalklegeTyngd.LETT: self._valj(t),
        ).grid(row=0, column=2, padx=(8, 4), pady=4)
        self._rad_holster.grid(row=2, column=0, sticky="ew", pady=(6, 0))
        self._rad_holster.grid_remove()
        
        for rad, ben_typ in enumerate(BenTyper):
            self._namn[ben_typ] = ctk.CTkLabel(self._rader_ben, text="", anchor="w")
            self._namn[ben_typ].grid(row=rad, column=0, sticky="ew", padx=8, pady=4)
            ctk.CTkButton(
                self._rader_ben,
                text="Välj ben",
                width=90,
                command=lambda bt=ben_typ: self._ben_callback(bt),
            ).grid(row=rad, column=2, padx=(8, 4), pady=4)
        self._rader_ben.grid(row=2, column=0, sticky="ew", pady=(6, 0))
        self._rader_ben.grid_remove()
        
        for rad, tyngd in enumerate(TYNGDER):
            self._namn[tyngd] = ctk.CTkLabel(self._rader, text="", anchor="w")
            self._namn[tyngd].grid(row=rad, column=0, sticky="ew", padx=8, pady=4)
            self._pris[tyngd] = ctk.CTkLabel(
                self._rader, text="", anchor="e", width=100, font=self._fet)
            self._pris[tyngd].grid(row=rad, column=1, sticky="e", padx=8, pady=4)
            ctk.CTkButton(
                self._rader,
                text="Välj plats",
                width=90,
                command=lambda t=tyngd: self._valj(t),
            ).grid(row=rad, column=2, padx=(8, 4), pady=4)
        self._rader.grid(row=2, column=0, sticky="ew", pady=(6, 0))
        self._rader.grid_remove()
 
    def _visa(self, namn):
        self._typ = self.TYPER[namn]
        self._hint.grid_remove()
 
        if self._typ in KRAVER_ROTATION:
            self._rotation.grid()
        
        else:
            self._rotation.grid_remove()
        
        if self._typ == VerkstadTyp.BEN:
            self._rad_ammoforvar.grid_remove()
            self._rad_holster.grid_remove()
            self._rader.grid_remove()
            self._rader_ben.grid()
            for ben_typ in BenTyper:
                self._namn[ben_typ].configure(text=ben_typ.value)
        
        elif self._typ == VerkstadTyp.AMMOFORVAR:
            self._rad_holster.grid_remove()
            self._rader.grid_remove()
            self._rader_ben.grid_remove()
            self._rad_ammoforvar.grid()
            self._namn[self._typ].configure(text="Ammoförvar")
 
        elif self._typ == VerkstadTyp.HOLSTER:
            self._rad_ammoforvar.grid_remove()
            self._rader.grid_remove()
            self._rader_ben.grid_remove()
            self._rad_holster.grid()
            self._namn[self._typ].configure(text="Hölster")
        
        else:
            self._rader.grid()
            self._rader_ben.grid_remove()
            self._rad_ammoforvar.grid_remove()
            self._rad_holster.grid_remove()
            for tyngd in TYNGDER:
                self._namn[tyngd].configure(text=komponentnamn(self._typ, tyngd))
                self._pris[tyngd].configure(text=formatera_pengar(verkstad_kostnad(self._typ, tyngd)))
 
    def _valj(self, tyngd):
        roterbart = None
        if self._typ in KRAVER_ROTATION:
            roterbart = {v: k for k, v in OMRADE_NAMN.items()}[self._rotation_val.get()]
        self._valj_callback(self._typ, tyngd, roterbart)
 
 
# ---------------------------------------------------------------------------
# Segmentinfo
# ---------------------------------------------------------------------------
 
# (label på knappen, namn att skicka till backend). Anpassa till SegmentInkorporering.
INKORPORERINGAR = (
    ("Delvis extern", SegmentInkorporering.DELVIS_EXTERN),
    ("Extern", SegmentInkorporering.EXTERN),
)
 
# (nyckel, rubrik, rad, kolumn, antal kolumner). Rubriken ligger på `rad`, värdet på `rad + 1`.
SEGMENT_FALT = (
    ("namn", "Namn", 0, 0, 1),
    ("rvk", "RVK", 0, 1, 1),
    ("rve", "RVE", 0, 2, 1),
    ("era", "ERA", 0, 3, 1),
    ("foremal", "Föremål", 2, 0, 1),
    ("klassificering", "Klassificering", 2, 1, 1),
    ("tyngd", "Tyngd", 2, 2, 1),
    ("inkorporering", "Inkorporering", 2, 3, 1),
    ("system", "System", 4, 0, 3),
    ("roterbar", "Roterbar", 5, 3, 1),
    ("ammunition", "Ammunition", 6, 0, 4)
)
 
# (nyckel, text). Nycklarna används som namn i segment_knappar och i GarageVy._segment_atgarder.
SEGMENT_KNAPPAR = (
    ("koppla_bort_foremal", "Koppla bort föremål"),
    ("koppla_bort_system", "Koppla bort system"),
    ("ta_bort", "Ta bort segment"),
    ("era", "ERA"),
    ("flytta_upp", "▲ Flytta upp"),
    ("flytta_ner", "▼ Flytta ner"),
)
 
 
# Enum-namn saknar å, ä och ö. Lägg till fler ord här vid behov.
ORDLISTA = {
    "balklege": "balkläge",
    "lett": "lätt",
    "forvar": "förvar",
    "hoger": "höger",
    "vanster": "vänster",
    "forprogrammerad": "förprogrammerad",
    "rokgranat": "rökgranat",
    "los": "LOS",
    "emp": "EMP",
    "heat": "HEAT",
}
 
 
def enum_text(varde):
    """VAPEN_BALKLEGE -> 'Vapen balkläge', LETT -> 'Lätt', None -> '–'."""
    if varde is None:
        return SAKNAS
    if isinstance(varde, Enum):
        ord_ = varde.name.lower().split("_")
        text = " ".join(ORDLISTA.get(o, o) for o in ord_)
        return text[:1].upper() + text[1:]
    return str(varde)
 
 
def segment_info(segment):
    """Allt som visas i segmentinfon, som text. Saknade attribut blir '–'."""
    foremal = getattr(segment, "foremal", None)
    inkorporering = getattr(
        segment, "segmen_inkorporering", getattr(segment, "segment_inkorporering", None)
    )
    system = getattr(segment, "system", None) or []
    roterbar = getattr(segment, "roterbar", None) or set()
    ammo_dict = getattr(foremal, "ammo_dict", None) or {}
 
    return {
        "namn": getattr(segment, "namn", SAKNAS),
        "rvk": getattr(segment, "rvk", SAKNAS),
        "rve": getattr(segment, "rve", SAKNAS),
        "era": getattr(segment, "era", SAKNAS),
        "foremal": SAKNAS if foremal is None else getattr(foremal, "namn", str(foremal)),
        "klassificering": enum_text(getattr(segment, "klassificering", None)),
        "tyngd": enum_text(getattr(segment, "tyngd", None)),
        "inkorporering": enum_text(inkorporering),
        "system": ", ".join(getattr(s, "namn", str(s)) for s in system) or SAKNAS,
        "roterbar": ", ".join(OMRADE_NAMN.get(o, str(o)) for o in roterbar) or SAKNAS,
        "ammunition" : "".join(f"{antal}x {getattr(ammo, "namn", str(ammo))} \n" for ammo, antal in ammo_dict.items()) or SAKNAS
    }
 
 
def ammo_knapptext(specialtyp):
    """PatronTyp har textvärden ('pansar sprängprojektil'), övriga enums visas via namnet."""
    varde = getattr(specialtyp, "value", None)
    text = varde if isinstance(varde, str) else enum_text(specialtyp)
    return text[:1].upper() + text[1:]
 
 
def ammo_alternativ(tillganglig):
    """Gör om svaret från garage.tillganglig_ammunition(adress) till
    [(knapptext, specialtyp, typ, storlek)]. Allt som inte är ett
    (specialtyper, typ, storlek)-svar, till exempel -1 eller None, ger en tom lista."""
    if not isinstance(tillganglig, tuple) or len(tillganglig) != 3:
        return []
    specialtyper, typ, storlek = tillganglig
    return [(ammo_knapptext(s), s, typ, storlek) for s in specialtyper]
 
 
def _ar_ledservo(segment):
    ledservo = getattr(SegmentKlass, "LEDSERVO", None)
    if ledservo is not None and getattr(segment, "klassificering", None) == ledservo:
        return True
    return str(getattr(segment, "namn", "")).lower() == "ledservo"
 
 
def segment_knappar(segment, segment_index, antal_segment):
    """Vilka knappar som är aktiva för ett segment. Reglerna är en tolkning av din lista,
    ändra dem här. Inaktiva knappar visas gråade så att layouten inte hoppar."""
    foremal = getattr(segment, "foremal", None)
    system = getattr(segment, "system", [])
    klassificering = getattr(segment, "klassificering", None)
    ar_balklege = klassificering in (SegmentKlass.VAPEN_BALKLEGE, SegmentKlass.SYSTEM_BALKLEGE)
    ar_lett_balklege = ar_balklege and getattr(segment, "tyngd", None) == BalklegeTyngd.LETT
    return {
        "koppla_bort_foremal": foremal is not None and klassificering != SegmentKlass.SYSTEM_BALKLEGE,
        "koppla_bort_system": len(system) != 0,
        "ta_bort": True,
        "era": True,
        "flytta_upp": segment_index > 0,
        "flytta_ner": segment_index < antal_segment - 1,
        "roterbar": _ar_ledservo(segment) or ar_lett_balklege,
        "inkorporering": ar_lett_balklege,
    }
 
 
class SegmentInfoVy(ctk.CTkFrame):
    """Info och knappar för det valda segmentet. Visas längst ner när du klickar på ett segment.
 
    atgarder är en dict med funktioner: 'stang' utan argument, 'roterbar' och 'inkorporering'
    med (adress, värde), 'fyll_ammunition' med (adress, typ, specialtyp, storlek),
    övriga med (adress)."""
 
    def __init__(self, master, atgarder):
        super().__init__(master, corner_radius=10)
        self._atgarder = atgarder
        self._adress = None
        self._falt = {}
        self._knappar = {}
        self.grid_columnconfigure(0, weight=1)
 
        # Rubrikrad med stängknapp
        topp = ctk.CTkFrame(self, fg_color="transparent")
        topp.grid(row=0, column=0, sticky="ew", padx=12, pady=(10, 4))
        topp.grid_columnconfigure(0, weight=1)
        self._rubrik = ctk.CTkLabel(
            topp, text="", anchor="w", font=ctk.CTkFont(size=14, weight="bold"))
        self._rubrik.grid(row=0, column=0, sticky="ew")
        ctk.CTkButton(
            topp, text="✕", width=32, fg_color="transparent",
            text_color=("gray20", "gray80"), command=self._atgarder["stang"],
        ).grid(row=0, column=1)
 
        # Info: rubrik över värde, fyra kolumner
        info = ctk.CTkFrame(self, fg_color="transparent")
        info.grid(row=1, column=0, sticky="ew", padx=12)
        for kolumn in range(4):
            info.grid_columnconfigure(kolumn, weight=1, uniform="segmentinfo")
        for nyckel, rubrik, rad, kolumn, bredd in SEGMENT_FALT:
            ctk.CTkLabel(
                info, text=rubrik, anchor="w", text_color="gray", font=ctk.CTkFont(size=11),
            ).grid(row=rad, column=kolumn, columnspan=bredd, sticky="w", padx=(0, 12))
            varde = ctk.CTkLabel(
                info, text="", anchor="w", justify="left",
                font=ctk.CTkFont(weight="bold"), wraplength=200 * bredd,
            )
            varde.grid(row=rad + 1, column=kolumn, columnspan=bredd, sticky="w",
                       padx=(0, 12), pady=(0, 6))
            self._falt[nyckel] = varde
 
        # Knappar
        knapprad = ctk.CTkFrame(self, fg_color="transparent")
        knapprad.grid(row=2, column=0, sticky="ew", padx=12, pady=(4, 4))
        for kolumn, (nyckel, text) in enumerate(SEGMENT_KNAPPAR):
            knapp = ctk.CTkButton(knapprad, text=text, command=lambda n=nyckel: self._kor(n))
            knapp.grid(row=0, column=kolumn, padx=(0, 8))
            self._knappar[nyckel] = knapp
 
        # Fyll på ammunition: en knapp per tillgänglig specialtyp (byggs i _visa_ammunition)
        self._ammorad = ctk.CTkFrame(self, fg_color="transparent")
        self._ammorad.grid(row=3, column=0, sticky="ew", padx=12, pady=(0, 4))
        ctk.CTkLabel(self._ammorad, text="Fyll på ammunition:").grid(
            row=0, column=0, padx=(0, 8))
        self._ammoknappar_ram = ctk.CTkFrame(self._ammorad, fg_color="transparent")
        self._ammoknappar_ram.grid(row=0, column=1, sticky="w")

        self._ammo_antal_var = tk.IntVar(value=1)
        self._ammo_antal_label = ctk.CTkLabel(self._ammorad, text=f"Antal: {int(self._ammo_antal_var.get())}")
        self._ammo_antal_label.grid(
            row=0, column=2, padx=(12, 6))
        self._ammo_slider = ctk.CTkSlider(
            self._ammorad,
            from_= -10,
            to=10,
            number_of_steps=20,
            variable=self._ammo_antal_var,
            command=lambda x= self._ammo_antal_var.get(): self._ammo_antal_label.configure(text=f"Antal: {int(x)}"),
            width=180,
        )
        self._ammo_slider.set(1)
        self._ammo_slider.grid(row=0, column=3, padx=(0, 8), sticky="ew")
        self._ammoknappar = []
        self._ammo_nycklar = []
        self._ammorad.grid_remove()
 
        # Inkorporering och roterbar
        val = ctk.CTkFrame(self, fg_color="transparent")
        val.grid(row=4, column=0, sticky="ew", padx=12, pady=(0, 10))
        ctk.CTkLabel(val, text="Inkorporering:").grid(row=0, column=0, padx=(0, 8))
        self._inkorporering = ctk.CTkSegmentedButton(
            val, values=[text for text, _ in INKORPORERINGAR], command=self._valj_inkorporering)
        self._inkorporering.grid(row=0, column=1, padx=(0, 24))
 
        ctk.CTkLabel(val, text="Roterbar:").grid(row=0, column=2, padx=(0, 8))
        self._rot_var = {}
        self._rot_rutor = []
 
        for kolumn, omrade in enumerate(Omrade):
            var = tk.BooleanVar(value=False)
            ruta = ctk.CTkCheckBox(
                val, text=OMRADE_NAMN[omrade], variable=var, width=90,
                command=lambda o=omrade : self._andra_roterbar(o))
            ruta.grid(row=0, column=3 + kolumn, padx=(0, 6))
            self._rot_var[omrade] = var
            self._rot_rutor.append(ruta)
 
    def visa(self, segment, adress, antal_segment, ammunition=()):
        """Fyller panelen med ett segments info. antal_segment = antal segment i enheten,
        ammunition = [(knapptext, specialtyp, typ, storlek)] från ammo_alternativ."""
        self._adress = adress
        self._rubrik.configure(
            text=f"Segment: {getattr(segment, 'namn', SAKNAS)}   "
                 f"({OMRADE_NAMN[adress.omrade]}, enhet {adress.enhet_index + 1}, "
                 f"plats {adress.segment_index + 1})"
        )
        info = segment_info(segment)
        for nyckel, text in info.items():
            self._falt[nyckel].configure(text=str(text))
        self._visa_ammunition(ammunition)
 
        aktiva = segment_knappar(segment, adress.segment_index, antal_segment)
        for nyckel, knapp in self._knappar.items():
            knapp.configure(state="normal" if aktiva[nyckel] else "disabled")
 
        self._inkorporering.set(info["inkorporering"])  # ingen vald om texten inte matchar
        self._inkorporering.configure(state="normal" if aktiva["inkorporering"] else "disabled")
 
        valda = set(getattr(segment, "roterbar", None) or [])
        for omrade, var in self._rot_var.items():
            var.set(omrade in valda)
        for ruta in self._rot_rutor:
            ruta.configure(state="normal" if aktiva["roterbar"] else "disabled")
            ruta.configure()
            
 
    def _visa_ammunition(self, alternativ):
        """En knapp per tillgänglig specialtyp. Raden göms när det inte finns några."""
        nycklar = [(s, t, z) for _, s, t, z in alternativ]
        if nycklar != self._ammo_nycklar:  # bygg bara om när alternativen har ändrats
            for knapp in self._ammoknappar:
                knapp.destroy()
            self._ammoknappar = []
            
            for kolumn, (text, specialtyp, typ, storlek) in enumerate(alternativ):
                knapp = ctk.CTkButton(
                    self._ammoknappar_ram, text=text,
                    command=lambda t=typ, s=specialtyp, z=storlek: self._fyll_ammunition(t, s, z),
                )
                knapp.grid(row=1, column=kolumn, padx=(0, 6))
                self._ammoknappar.append(knapp)
            self._ammo_nycklar = nycklar
        if alternativ:
            self._ammorad.grid()
        else:
            self._ammorad.grid_remove()
 
    def _fyll_ammunition(self, typ, specialtyp, storlek):
        antal = int(self._ammo_antal_var.get())
        self._atgarder["fyll_ammunition"](antal, typ, specialtyp, storlek, self._adress)
 
    def _kor(self, nyckel):
        self._atgarder[nyckel](self._adress)
 
    def _valj_inkorporering(self, text):
        self._atgarder["inkorporering"](self._adress, dict(INKORPORERINGAR)[text])
 
    def _andra_roterbar(self, vald):
        self._atgarder["roterbar"](self._adress, vald)
 
 
# ---------------------------------------------------------------------------
# Hela garaget
# ---------------------------------------------------------------------------
 
class GarageVy(ctk.CTkFrame):
    """Aktiv mech i flikar till vänster, pengar och förvar till höger."""
 
    def __init__(self, master, garage):
        super().__init__(master, corner_radius=0)
 
        self.garage = garage
 
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=1, minsize=280)
        self.grid_rowconfigure(0, weight=1)
 
        self.flikar = ctk.CTkTabview(self, corner_radius=10)
        self.flikar.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(8, 4),
            pady=8,
        )
 
        self.flikar.add("Kroppsdelar")
        self.flikar.add("Mechblad")
        self.flikar.add("Butik")
        self.flikar.add("Verkstad")
 
        self.mech_vy = KroppsdelsVy(self.flikar.tab("Kroppsdelar"), self.klicka_segment)
        self.mech_vy.pack(fill="both", expand=True, padx=4, pady=4)

        self.mechblad_vy = MechbladVy(self.flikar.tab("Mechblad"), self.kernverde, self.justera)
        self.mechblad_vy.pack(fill="both", expand=True, padx=4, pady=4)
 
        self.butik_vy = ButikVy(self.flikar.tab("Butik"), self.kop)
        self.butik_vy.pack(fill="both", expand=True, padx=4, pady=4)
 
        self.verkstad_vy = VerkstadVy(self.flikar.tab("Verkstad"), self.valj_komponent, self.valj_ben)
        self.verkstad_vy.pack(fill="both", expand=True, padx=4, pady=4)
 
        self.forvar_vy = ForvarVy(self, self.klicka_foremal)
        self.forvar_vy.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(4, 8),
            pady=8,
        )
 
        # Segmentinfo: öppnas längst ner när du klickar på ett segment.
        self._valt_segment = None  # SegmentAdress för segmentet vars info visas
        self.segmentinfo_vy = SegmentInfoVy(self, self._segment_atgarder())
        self.segmentinfo_vy.grid(row=1, column=0, sticky="ew", padx=(8, 4), pady=(0, 8))
        self.segmentinfo_vy.grid_remove()
 
        # En väntande åtgärd är "välj något, klicka sedan på platsen".
        # Den används både för att koppla föremål och för att bygga i verkstaden.
        self._vantande = None  # (beskrivning, utfor, ny_plats_ok)
 
        self._status = ctk.CTkLabel(self, text="", anchor="w")
        self._status.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 8))
        self._valt_foremal = None  # (ForvarTyp, index) för föremålet i förvaret som är valt
 
        # Knapparna bredvid statusraden. Sälj visas bara när ett föremål i förvaret är valt.
        self._atgardsknappar = ctk.CTkFrame(self, fg_color="transparent")
        self._salj = ctk.CTkButton(
            self._atgardsknappar, text="Sälj", width=80,
            fg_color="#b3261e", hover_color="#8c1d18", command=self.salj_foremal,
        )
        self._salj.grid(row=0, column=0, padx=(0, 8))
        self._avbryt = ctk.CTkButton(
            self._atgardsknappar, text="Avbryt", width=80, command=self.avbryt_atgard)
        self._avbryt.grid(row=0, column=1)
        self.winfo_toplevel().bind("<Escape>", lambda _event: self.avbryt_atgard())
 
        self.uppdatera()
 
    def uppdatera(self):
        """Läser om allt från garaget. Anropa efter varje ändring."""
        mech = self.garage.aktiv_mech
        self.winfo_toplevel().title(f"Garage: {mech.name}")
 
        self.mech_vy.uppdatera(mech.enhetslista)
        self.mechblad_vy.uppdatera(mech)
        self.forvar_vy.uppdatera(
            self.garage.forvar,
            self.garage.pengar,
        )
        self._uppdatera_segmentinfo()
 
    def kop(self, typ, foremal_id):
        """Köper ett föremål via garaget och ritar om allt."""
        if typ == ForvarTyp.VAPEN:
            self.garage.kop_vapen(foremal_id)
        elif typ == ForvarTyp.SYSTEM:
            self.garage.kop_system(foremal_id)
        elif typ == ForvarTyp.PANSAR:
            pansartyp, tjocklek = foremal_id
            self.garage.kop_pansar(pansartyp, tjocklek)
        self.uppdatera()
 
    # --- Väntande åtgärder ---------------------------------------------------
 
    def starta_atgard(self, beskrivning, utfor, ny_plats_ok=False, valt_foremal=None):
        """Väntar på ett klick på ett segment i Kroppsdelar. utfor(segment_adress) körs då.
        valt_foremal = (ForvarTyp, index) när åtgärden gäller ett föremål i förvaret,
        då visas även Sälj."""
        self._vantande = (beskrivning, utfor, ny_plats_ok)
        self._valt_foremal = valt_foremal
        self.flikar.set("Kroppsdelar")
        text = f"{beskrivning}: klicka på ett segment i Kroppsdelar"
        if ny_plats_ok:
            text += " (eller '+ Ny enhet här')"
        if valt_foremal is not None:
            text += ". Sälj säljer föremålet"
        self._status.configure(text=text + ". Esc avbryter.")
        if valt_foremal is None:
            self._salj.grid_remove()
        else:
            self._salj.grid()
        self._atgardsknappar.grid(row=2, column=1, sticky="e", padx=12, pady=(0, 8))
 
    def avbryt_atgard(self, meddelande=""):
        self._vantande = None
        self._valt_foremal = None
        self._status.configure(text=meddelande)
        self._atgardsknappar.grid_remove()
 
    def _ar_ny_plats(self, adress):
        """True om adressen pekar efter sista enheten i området ('+ Ny enhet här')."""
        enheter = self.garage.aktiv_mech.enhetslista.omraden[adress.omrade]
        return adress.enhet_index >= len(enheter)
 
    def klicka_foremal(self, foremal_typ, foremal_index):
        foremal = self.garage.forvar[foremal_typ][foremal_index]
        self.starta_atgard(
            f"Koppla {foremal.namn}",
            lambda adress: self.garage.koppla_foremal(foremal_typ, foremal_index, adress),
            valt_foremal=(foremal_typ, foremal_index),
        )
            
 
    def salj_foremal(self):
        """Säljer föremålet som är valt i förvaret."""
        if self._valt_foremal is None:
            return
        typ, index = self._valt_foremal
        try:
            foremal = self.garage.forvar[typ][index]
            pris = self.garage.selj_fran_garage(typ, index)
        except IndexError:  # förvaret har ändrats sedan föremålet valdes
            self.avbryt_atgard("Sälj: föremålet finns inte kvar i förvaret.")
            self.uppdatera()
            return
        except Exception as fel:
            self._status.configure(text=f"Sälj: {fel}")
            return
        if pris is None:  # en selj_fran_garage utan returvärde betalar tillbaka hela kostnaden
            pris = foremal.kostnad
        self.avbryt_atgard(f"Sålde {foremal.namn} för {formatera_pengar(pris)}.")
        self.uppdatera()
 
    def valj_komponent(self, typ, tyngd, roterbart_omrade):
        beskrivning, utfor = bygg_verkstadsatgard(self.garage, typ, tyngd, roterbart_omrade)
        kostnad = verkstad_kostnad(typ, tyngd)
        self.starta_atgard(beskrivning, utfor, ny_plats_ok=True)
 
    def valj_ben(self, ben_typ):
        self.garage.aktiv_mech.legg_till_ben(ben_typ)
        self.flikar.set("Kroppsdelar")
        self.uppdatera()
 
    def klicka_segment(self, segment_adress):
        if self._vantande is None:
            if self._ar_ny_plats(segment_adress):
                self._status.configure(
                    text="Välj först ett föremål i förvaret eller något i Verkstad.")
            else:
                self.visa_segment(segment_adress)
            return
 
        beskrivning, utfor, ny_plats_ok = self._vantande
        if not ny_plats_ok and self._ar_ny_plats(segment_adress):
            self._status.configure(text=f"{beskrivning}: välj ett befintligt segment.")
            return
 
        resultat = utfor(segment_adress)

        if resultat == -1:
            self._status.configure(text=f"{beskrivning}: det går inte att placera där.")
            return
 
        self.avbryt_atgard(f"Klart: {beskrivning.lower()}.")
        self.uppdatera()
 
    # --- Segmentinfo -----------------------------------------------------------
 
    def visa_segment(self, adress):
        self._valt_segment = adress
        self._uppdatera_segmentinfo()
 
    def stang_segmentinfo(self):
        self._valt_segment = None
        self.segmentinfo_vy.grid_remove()
 
    def _uppdatera_segmentinfo(self):
        """Läser om det valda segmentet. Stänger panelen om segmentet inte finns kvar."""
        adress = self._valt_segment
        if adress is None:
            return
        try:
            enhet = self.garage.aktiv_mech.enhetslista.omraden[adress.omrade][adress.enhet_index]
            segment = enhet.segment[adress.segment_index]
        except (KeyError, IndexError):
            self.stang_segmentinfo()
            return
        ammunition = self._tillganglig_ammunition(segment, adress)
        self.segmentinfo_vy.visa(segment, adress, len(enhet.segment), ammunition)
        self.segmentinfo_vy.grid()
 
    def _tillganglig_ammunition(self, segment, adress):
        """Alternativen att fylla på med, som [(text, specialtyp, typ, storlek)].
        Tom för segment som inte är ammunitionsförvar."""
        if getattr(segment, "klassificering", None) != SegmentKlass.AMMUNITIONSFORVAR:
            return []
        try:
            return ammo_alternativ(self.garage.tillganglig_ammunition(adress))
        except AttributeError:  # förvaret har inget associerat vapen
            return []
 
    def _segment_atgarder(self):
        return {
            "stang": self.stang_segmentinfo,
            "koppla_bort_foremal": self.koppla_bort_foremal,
            "koppla_bort_system" : self.koppla_bort_system,
            "ta_bort": self.ta_bort_segment,
            "era" : lambda adress: self.justera_era(adress),
            "flytta_upp": lambda adress: self.flytta_segment(adress, -1),
            "flytta_ner": lambda adress: self.flytta_segment(adress, +1),
            "fyll_ammunition": self.fyll_pa_ammunition,
            "roterbar": self.satt_roterbar,
            "inkorporering": self.satt_inkorporering,
        }
 
    # Layout-stubbar: byt ut mot anrop till garaget och avsluta med self.uppdatera().
 
    def _ej_kopplat(self, vad, adress):
        self._status.configure(
            text=f"{vad}: inte kopplat till garaget än "
                 f"({OMRADE_NAMN[adress.omrade]}, enhet {adress.enhet_index}, "
                 f"segment {adress.segment_index})."
        )
 
    def koppla_bort_foremal(self, adress):
        self.garage.koppla_bort_vapen(adress)
        self.uppdatera()
 
    def koppla_bort_system(self, adress):
        self.garage.koppla_bort_system(0, adress)
        self.uppdatera()

    def ta_bort_segment(self, adress):
        self.garage.ta_bort_segment(adress)
        self.uppdatera()
 
    def flytta_segment(self, adress, steg):
        """steg = -1 flyttar upp i enheten, +1 flyttar ner."""
        self.garage.aktiv_mech.flytta_segment(steg, adress)
        self.uppdatera()
        #self._ej_kopplat("Flytta segment " + ("upp" if steg < 0 else "ner"), adress)
 
    def justera_era(self, adress):
        self.garage.justera_era(adress)
        self.uppdatera()

    def fyll_pa_ammunition(self, antal, typ, specialtyp, storlek, adress):
        """Fyller på 1 ammunition av vald specialtyp i segmentet."""
        try:
            self.garage.fyll_pa_ammunition(antal, typ, specialtyp, storlek, adress)
        except Exception as fel:
            self._status.configure(text=f"Fyll på ammunition: {fel}")
            return
       

        self.uppdatera()
 
    def satt_roterbar(self, adress, omraden):
        """omraden = lista med Omrade som ska vara roterbara."""
        self.garage.legg_till_roterbar(omraden, adress)
        self.uppdatera()
 
    def satt_inkorporering(self, adress, inkorporering):
        """inkorporering = 'INTERN', 'DELVIS_EXTERN' eller 'EXTERN'."""
        self.garage.set_inkorporering(inkorporering, adress)
        self.uppdatera()

    def kernverde(self, ny):
        self.garage.justera_kern_grundegenskaper(ny)
        self.uppdatera()

    def justera(self, grundegenskap, ny):
        """Justera grundegenskapen på mechbladet. Anropas från MechbladVy."""
        self.garage.aktiv_mech.kalibrera_kern_egenskap(grundegenskap, ny)
        self.uppdatera()

# ---------------------------------------------------------------------------
# Start
# ---------------------------------------------------------------------------
 
def starta_gui(garage):
    """Startar CustomTkinter-fönstret."""
    rot = ctk.CTk()
    rot.geometry("1300x720")
    rot.minsize(900, 600)
 
    vy = GarageVy(rot, garage)
    vy.pack(fill="both", expand=True)
 
    rot.mainloop()
