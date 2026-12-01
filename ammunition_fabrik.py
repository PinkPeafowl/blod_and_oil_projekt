from foremal import (
    Ammunition, AmmunitionsTyp,
    PatronTyp, BalteTyp, MissilTyp, GranatTyp, DronareTyp,
    KaliberStorlek, MissilStorlek, GranatStorlek, DronareStorlek,
)
from foremal_fabrik import DATA_MAPP, las_json

# Vilken enum "specialtyp" respektive "storlek" tolkas med beror på ammunitionstypen
ENUMS = {
    AmmunitionsTyp.PATRON:  (PatronTyp,  KaliberStorlek),
    AmmunitionsTyp.BALTE:   (BalteTyp,   KaliberStorlek),
    AmmunitionsTyp.MISSIL:  (MissilTyp,  MissilStorlek),
    AmmunitionsTyp.GRANAT:  (GranatTyp,  GranatStorlek),
    AmmunitionsTyp.DRONARE: (DronareTyp, DronareStorlek),
}

# Hur namnet sätts ihop. Ändra fritt, det är bara visningstext.
NAMNMALL = {
    AmmunitionsTyp.PATRON:  "{storlek} {spec}",         # 105mm pansar projektil
    AmmunitionsTyp.BALTE:   "{storlek} {spec} bälte",   # 20mm mark till luft bälte
    AmmunitionsTyp.MISSIL:  "{spec}, {storlek}",        # lock on, medium missil
    AmmunitionsTyp.GRANAT:  "{spec} ({storlek})",       # brandgranat (40mm granat)
    AmmunitionsTyp.DRONARE: "{spec} {storlek}",         # attack quadkopter
}

def _text(medlem):
    """Enumens värde om det är en text, annars namnet (LOCK_ON -> 'lock on')."""
    if isinstance(medlem.value, str):
        return medlem.value
    return medlem.name.replace("_", " ").lower()


def ammunitionsnamn(typ, specialtyp, storlek):
    return NAMNMALL[typ].format(spec=_text(specialtyp), storlek=_text(storlek))


def las_ammunitionspriser(mapp=DATA_MAPP / "ammunition"):
    """Läser alla filer och returnerar {(typ, specialtyp, storlek): kostnad}.
    Stavfel i en fil ger ett tydligt fel direkt vid start."""
    priser = {}
    for sokvag in sorted(mapp.glob("*.json")):
        data = las_json(sokvag)
        kalla = sokvag.name
        typ = AmmunitionsTyp[data["typ"]]
        spec_enum, storlek_enum = ENUMS[typ]
        for spec_namn, rad in data["priser"].items():
            spec = spec_enum[spec_namn]
            for storlek_namn, kostnad in rad.items():
                storlek = storlek_enum[storlek_namn]
                priser[(typ, spec, storlek)] = kostnad
    return priser


AMMUNITIONSPRISER = las_ammunitionspriser()


def skapa_ammunition(typ, specialtyp, storlek):
    """skapa_ammunition(AmmunitionsTyp.PATRON, PatronTyp.PANSAR_PROJEKTIL, KaliberStorlek.KALIBER_105)"""
    try:
        kostnad = AMMUNITIONSPRISER[(typ, specialtyp, storlek)]
    except KeyError:
        raise ValueError(
            f"Ingen ammunition finns för {typ.name} / {specialtyp.name} / {storlek.name}"
        ) from None
    return Ammunition(ammunitionsnamn(typ, specialtyp, storlek), 0, kostnad, typ, specialtyp, storlek)


def tillgangliga_specialtyper(typ, storlek):
    """Vilka specialtyper som finns för en viss typ och storlek, t.ex. för ett vapen:
    tillgangliga_specialtyper(vapen.typ, vapen.storlek)"""
    return [spec for (t, spec, s) in AMMUNITIONSPRISER if t == typ and s == storlek]
