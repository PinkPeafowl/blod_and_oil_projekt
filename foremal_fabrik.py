import json
from pathlib import Path

from mech import (BalklegeTyngd, SegmentKlass)
from foremal import (
    Vapen, AmmunitionsTyp, 
    KaliberStorlek, MissilStorlek, GranatStorlek, DronareStorlek, Pansar, System, Ammunition
)

DATA_MAPP = Path(__file__).parent / "data"

# Vilken enum "storlek" tolkas med beror på ammunitionstypen
STORLEK_ENUM = {
    AmmunitionsTyp.PATRON:  KaliberStorlek,
    AmmunitionsTyp.BALTE:   KaliberStorlek,
    AmmunitionsTyp.MISSIL:  MissilStorlek,
    AmmunitionsTyp.GRANAT:  GranatStorlek,
    AmmunitionsTyp.DRONARE: DronareStorlek,
    AmmunitionsTyp.ROK:     None,
    AmmunitionsTyp.BRANSLE: None,
    AmmunitionsTyp.LASER :  None,
    AmmunitionsTyp.NARSTRID : None
}

def las_json(sokvag):
    return json.loads(Path(sokvag).read_text(encoding="utf-8"))


def las_mallar(mapp):
    """Filnamnet (utan .json) blir mallens id: kanon_105.json -> 'kanon_105'."""
    return {p.stem: las_json(p) for p in sorted(Path(mapp).glob("*.json"))}

VAPEN_MALLAR = las_mallar(DATA_MAPP / "vapen")
PANSAR_MALLAR = las_mallar(DATA_MAPP / "pansar")
SYSTEM_MALLAR = las_mallar(DATA_MAPP / "system")
AMMO_MALLAR = las_mallar(DATA_MAPP / "ammo")

def skapa_vapen(mall):
    """Bygger ett NYTT Vapen-objekt från en mall (dict)."""

    typ = AmmunitionsTyp[mall["typ"]]
    storlek_enum = STORLEK_ENUM[typ]
    if storlek_enum is None:
        storlek = None
    else:
        storlek = storlek_enum[mall["storlek"]]
    tyngd = BalklegeTyngd[mall["tyngd"]]

    return Vapen(
        namn=mall["namn"],
        otymplighet=mall["otymplighet"],
        kostnad=mall["kostnad"],
        ammunitionsforvar_max=mall["ammunitionsforvar_max"],
        storlek=storlek,
        typ=typ,
        tyngd=tyngd,
    )

def skapa_vapen_fran_id(vapen_id):
    """skapa_vapen_fran_id('kanon_105') -> ett nytt Vapen."""
    try:
        mall = VAPEN_MALLAR[vapen_id]
    except KeyError:
        raise KeyError(
            f"Okänt vapen '{vapen_id}'. Finns: {', '.join(VAPEN_MALLAR)}"
        ) from None
    return skapa_vapen(mall)

def skapa_alla_vapen():
    return {vapen_id: skapa_vapen_fran_id(vapen_id) for vapen_id in VAPEN_MALLAR}

def skapa_system(mall):
    tyngd = None if mall["tyngd"] == "None" else BalklegeTyngd[mall["tyngd"]]
    forutsattning = SegmentKlass[mall["forutsattning"]]

    return System(
        namn=mall["namn"],
        otymplighet=mall["otymplighet"],
        kostnad=mall["kostnad"],
        tyngd=tyngd,
        forutsattning=forutsattning
    )

def skapa_system_fran_id(system_id):
    try:
        mall = SYSTEM_MALLAR[system_id]
    except KeyError:
        raise KeyError(
            f"Okänt system '{system_id}'. Finns: {', '.join(SYSTEM_MALLAR)}"
        ) from None
    return skapa_system(mall)

def skapa_pansar(pansartyp, tjocklek):
    mall = PANSAR_MALLAR[pansartyp][tjocklek]

    return Pansar(
            namn=mall["namn"],
            otymplighet=mall["otymplighet"],
            kostnad=mall["kostnad"],
            rvk=mall["rvk"],
            rve=mall["rve"]
    )

def skapa_ammo(ammotyp, speciell_typ, storlek):
    mall = AMMO_MALLAR[ammotyp.value]
    return Ammunition()

    pass
