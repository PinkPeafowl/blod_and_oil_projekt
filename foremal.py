from abc import ABC, abstractmethod
from enum import Enum

class AmmunitionsTyp(Enum):
    PATRON = "patron"
    BALTE = "bälte"
    MISSIL = "missil"
    GRANAT = "granat"
    DRONARE = "drönare"
    ROK = "rök"
    LASER = "laser"
    BRANSLE = "bränsle"
    NARSTRID = "närstrid"

class KaliberStorlek(Enum):
    KALIBER_105 = "105mm"
    KALIBER_125 = "125mm"
    KALIBER_155 = "155mm"
    KALIBER_20 = "20mm"
    KALIBER_88 = "88mm"
    KALIBER_30 = "30mm"
    KALIBER_40 = "40mm"
    KALIBER_MGNT = "mgnt"
    KALIBER_12 = "12.7mm"
    
class MissilStorlek(Enum):
    LATT_MISSIL = "liten missil"
    MEDIUM_MISSIL = "medium missil"
    TUNG_MISSIL = "stor missil"
    
class GranatStorlek(Enum):
    GRANAT_40 = "40mm granat"
    GRANAT_120 = "120mm granat"

class DronareStorlek(Enum):
    QUADKOPTER = "quadkopter"
    MARKBUNDEN = "markbunden"
    FLYGPLAN = "flygplan"

class DronareTyp(Enum):
    ANTIBALISTISK = "antibalistisk"
    ATTACK = "attack"
    KAMIKAZE = "kamikaze"
    REPARATION = "reparation"
    SENSOR = "sensor"

class GranatTyp(Enum):
    BRANDGRANAT = "brandgranat"
    EMP_GRANAT  = "emp granat"
    FRAGMENTATIONSGRANAT = "fragmentationsgranat"
    HEAT_GRANAT = "pansar spränggranat"
    MANUELLT_AKTIVERAD = "manuellt aktiverad"
    ROKGRANAT  = "rökgranat"

class PatronTyp(Enum):
    PANSAR_PROJEKTIL = "pansar projektil"
    PANSAR_SPRENGPROJEKTIL = "pansar sprängprojektil"
    SPRENG_PROJEKTIL = "sprängprojektil"
    PANSAR_BRANDPROJEKTIL = "pansar brandprojektil"
    KARTESCH_PROJEKTIL = "kartesch projektil"

class BalteTyp(Enum):
    PANSAR_PROJEKTIL = "pansar projektil"
    MARK_TILL_LUFT  = "mark-till-luft"
    LUFT_TILL_LUFT = "luft-till-luft"
    LUFT_TILL_MARK = "luft till mark"
    HELMANTLAD = "helmantlad"

class MissilTyp(Enum):
    RAKET = "raket"
    LOS_STYRD = "LOS styrd"
    FORPROGRAMMERAD = "förprogramerad"
    LOCK_ON = "lock on"
    ANTIBALISTISK = "antibalistisk"

class Foremal(ABC):
    def __init__(self, namn, otymplighet, kostnad):
        self.namn = namn
        self.otymplighet = otymplighet
        self.kostnad = kostnad

    def get_namn(self):
        return self.namn

    def set_namn(self, namn):
        self.namn = namn

class System(Foremal):
    def __init__(self, namn, otymplighet, kostnad,
                 tyngd, forutsattning):
        super().__init__(namn, otymplighet, kostnad)
        self.tyngd = tyngd
        self.forutsattning = forutsattning
        
class Vapen(Foremal):
    def __init__(self, namn, otymplighet, kostnad,
                 ammunitionsforvar_max, storlek, typ, tyngd):
        super().__init__(namn, otymplighet, kostnad)
        self.ammunitionsforvar_max = ammunitionsforvar_max
        
        self.storlek = storlek
        self.typ = typ

        self.tyngd = tyngd

        self.ammunitionsforvar = 0  # sätts när vapnet kopplas till ett förvar

class Ammunitionsforvar(Foremal):
      def __init__(self, namn, otymplighet, kostnad, vapen):
        super().__init__(namn, otymplighet, kostnad)
        self.associerat_vapen = vapen
        self.ammo_dict = {}


class Ammunition(Foremal):
     def __init__(self, namn, otymplighet, kostnad, 
                typ, specialtyp, storlek):
        super().__init__(namn, otymplighet, kostnad)
        self.typ = typ
        self.specialtyp = specialtyp
        self.storlek = storlek

class Pansar(Foremal):
    def __init__(self, namn, otymplighet, kostnad, 
                rvk, rve):
        super().__init__(namn, otymplighet, kostnad)
        self.rvk = rvk
        self.rve = rve

