from enum import Enum
from foremal import *
#from foremal_fabrik import *
from chassikerna import Chassikarna
from dataclasses import dataclass

class Belastad(Enum):
    EJ_BELASTAD = "ej belastad"
    NAGOLUNDA_BELASTAD = "någolunda belastad"
    TUNGT_BELASTAD = "tungt belastad"
    OUTHERDLIGT_BELASTAD = "outhärdligt belastad"

class SegmentInkorporering(Enum):
    INTERN = 1
    EXTERN = 2
    DELVIS_EXTERN = 3

class Omrade(Enum):
    FRAMSIDA = 1
    BAKSIDA = 2
    HOGER_SIDA = 3
    VENSTER_SIDA = 4

class BalklegeTyngd(Enum):
    LETT = 1
    MEDIUM = 2
    TUNG = 3

class EnhetKlass(Enum):
    BALKLEGE = 1
    BEN = 3
    CHASSI = 4
    VINSCH = 16
    REPARATIONS_ENHET = 17
    FALTFORTIFIKATIONS_UTRUSTNING = 18
    

class SegmentKlass(Enum):
    FRITT_BALKLEGE = 1
    MANIPULATOR = 2
    VAPEN_BALKLEGE = 3
    SYSTEM_BALKLEGE = 4
    HOLSTER = 5
    AMMUNITIONSFORVAR = 6
    AUTOMATLADDARE = 7
    
    SENSORER = 8
    DATA_KERNA = 9
    COCKPIT = 10
    MOTOR = 11
    KYLSYSTEM = 12
    BRENSLESYSTEM = 13

    LEDSERVO = 14

    BEN = 15
    
    STORSANDARE = 19



class BenTyper(Enum):
    TVABENT = "Tvåbent"
    DIGITIGRADE_TVABENT = "Digitigrade tvåbent"
    FLERBENT = "Flerbent"
    LEDADE_LARVBAND = "Ledade larvband"
    SKOVELBEN = "Skovelben"
    STABILISATORBEN = "Stabilisatorben"

class KamouflageTyper(Enum):
    PASSIVT = 1
    AKTIVT = 2
    MOTIVLACKERING = 3

@dataclass(frozen=True)
class SegmentAdress:
    omrade: Omrade
    enhet_index: int
    segment_index: int

BALKLEGE_NAMN =  {
    BalklegeTyngd.LETT :    "lätt balkläge",
    BalklegeTyngd.MEDIUM :  "medium balkläge",
    BalklegeTyngd.TUNG :    "tungt balkläge", 
    }

BELASTNING_MALUS = {
    Belastad.EJ_BELASTAD : 0,
    Belastad.NAGOLUNDA_BELASTAD : -2,
    Belastad.TUNGT_BELASTAD : -5,
    Belastad.OUTHERDLIGT_BELASTAD : -8
}

class FA:
    def __init__(self, pigg, belastning):
        self.pigg = pigg + BELASTNING_MALUS[belastning]
        self.toppskick = int(self.pigg + self.pigg/3)
        self.utvilad = int((2*self.pigg)/3)
        self.trott = -1
        self.utmattad = int(-self.pigg/3)
        self.slut = int(-(2*self.pigg)/3)
        self.medvetslos = int(-self.pigg)

        self.belastad : Belastad

class Inventarium:
    def __init__(self):
        
        self.i_inventarium = 0
        self.belastad = Belastad.EJ_BELASTAD
        self.tillatet = True
    
    def init_kolumner(self):
        mod = self.berformaga%5
        kol_var = (self.berformaga//5)*10
        slut_varde = 0

        self.kolumner = {Belastad.EJ_BELASTAD : 0, 
                        Belastad.NAGOLUNDA_BELASTAD : 0, 
                        Belastad.TUNGT_BELASTAD : 0, 
                        Belastad.OUTHERDLIGT_BELASTAD : 0}

        belastningar = [Belastad.EJ_BELASTAD, Belastad.EJ_BELASTAD, Belastad.NAGOLUNDA_BELASTAD, Belastad.TUNGT_BELASTAD, Belastad.OUTHERDLIGT_BELASTAD]
        
        varde = 0
        for tillstand in belastningar:
            varde += kol_var
            if mod > 0:
                varde += 10
                mod -= 1
            
            self.kolumner[tillstand] = varde

    def uppdatera_berformaga(self, sty):
        self.berformaga = ((3*sty)/10)//3 + 5

        self.init_kolumner()
        self.calc_belastning

    def calc_belastning(self):
        temp = self.i_inventarium
        for var, kol in self.kolumner.items():
            if  temp >= kol:
                continue
            else:
                self.belastad = var
                break
                
        svar = True if 0 <= self.i_inventarium and self.i_inventarium <= sum(self.kolumner[i] for i in self.kolumner.keys()) else False
        self.tillatet = svar

    def justera_inventarium(self, otymplighet):
        self.i_inventarium += otymplighet
        self.calc_belastning()

class Mech:
    def __init__(self, name):
        self.name = name
        self.ben_modifikation = [1, 1, 1] # FYS, MOT, STY mods

        self.inventarium = Inventarium()

        self.karna = Chassikarna(1)
        self.set_kern_egenskaper(1)

        self.legetim_mech = True
        self.kalibrerad = True
        self.uppdatera_fran_karna()

        self.calc_helsa()
        self.calc_talighetstroskel()
        self.calc_forflyttning()
        self.calc_koordination()
        self.calc_fa(self.inventarium.belastad)

        self.enhetslista = EnhetsLista()

    def uppdatera_fran_karna(self):
        self.fys = int(self.karna.varde("fys") * self.ben_modifikation[0])
        self.mot = int(self.karna.varde("mot") * self.ben_modifikation[1])
        self.sty = int(self.karna.varde("sty") * self.ben_modifikation[2])
        self.sto = int(self.karna.varde("sto") )
        self.karna.ar_kalibrerad()
        self.calc_helsa()
        self.calc_talighetstroskel()
        self.calc_forflyttning()
        self.calc_koordination()
        self.calc_fa(self.inventarium.belastad)
        self.inventarium.uppdatera_berformaga(self.sty)
        self.ar_mech_legitim()
        self.calc_verklig()

    def ar_mech_legitim(self):
        self.legetim_mech = self.karna.kalibrerad and self.inventarium.tillatet


    def set_kern_egenskaper(self, x: int):
        self.karna.set_x(x)
        self.uppdatera_fran_karna()


    def calc_verklig(self):
        self.lengd = f"{4E-2 * self.sto + 0.4} meter"
        self.vikt = f"{0.4 * self.sto + 3.5} ton"
        self.hastighet = f"{(100/3) * self.forflyttning} km/h"

    def kalibrera_kern_egenskap(self, grundegenskap: str, justering: int):
        self.karna.justera(grundegenskap, justering)
        self.karna.ar_kalibrerad()
        self.uppdatera_fran_karna()


    def justera_inventarium(self, otymplighet):
        self.inventarium.justera_inventarium(otymplighet)
        self.calc_fa(self.inventarium.belastad)
        self.ar_mech_legitim()


    def legg_till_kern_chassi(self):
        sensorer = Segment("sensorer", SegmentKlass.SENSORER)
        sensorer.set_segment_inkorporering(SegmentInkorporering.EXTERN)
        data_kerna = Segment("Data-kärna", SegmentKlass.DATA_KERNA)
        cockpit = Segment("Cockpit (pilot)", SegmentKlass.COCKPIT)
        fram = Enhet("För", [sensorer, data_kerna, cockpit], EnhetKlass.CHASSI)

        motor = Segment("Motor", SegmentKlass.MOTOR)
        kylsystem = Segment("Kylsystem", SegmentKlass.KYLSYSTEM)
        brensletank = Segment("Bränsletank", SegmentKlass.BRENSLESYSTEM)
        bak = Enhet("Bak", [motor, kylsystem, brensletank], EnhetKlass.CHASSI)

        self.enhetslista.legg_till_enhet(fram, SegmentAdress(Omrade.FRAMSIDA, 0, 0))
        self.enhetslista.legg_till_enhet(bak, SegmentAdress(Omrade.BAKSIDA, 0, 0))


    def calc_fa(self, belastad):
        self.fa = FA(int((self.fys+2)/10), belastad)


    def calc_helsa(self):
        self.helsa = int((self.fys+self.sty+self.sto)/20)


    def calc_talighetstroskel(self):
        self.talighetstroskel = int((self.fys+self.sty+self.sto)/30)


    def calc_forflyttning(self):
        self.forflyttning = (2 + (2*self.mot + self.sto) // 200)


    def calc_koordination(self):
        if 2* self.mot <= 1:
            self.koordination = 0
        elif 2* self.mot <= 10:
            self.koordination = 1
        elif 2* self.mot <= 21:
            self.koordination = 2
        elif 2* self.mot <= 34:
            self.koordination = 3
        elif 2* self.mot <= 55:
            self.koordination = 4
        else: 
            self.koordination = -1

    def koppla_vapen_till_balklege(self, vapen : Vapen, segment_adress):
        
        vapen_balk : Segment = self.enhetslista.get_segment(segment_adress)

        if (vapen_balk.klassificering != SegmentKlass.FRITT_BALKLEGE or vapen_balk.tyngd != vapen.tyngd):
            return -1

        self.justera_inventarium(vapen.otymplighet)        
        
        vapen_balk.set_namn(vapen.namn)
        vapen_balk.set_foremal(vapen)
        vapen_balk.set_segment_inkorporering(SegmentInkorporering.EXTERN)
        vapen_balk.klassificering = SegmentKlass.VAPEN_BALKLEGE
        vapen_balk.add_roterbar(segment_adress.omrade)

        if vapen.tyngd != BalklegeTyngd.LETT and vapen.storlek != None:
            self.legg_till_ammunitionsforvar(segment_adress)
            self.set_ammunitionsforvar(vapen, segment_adress)
            
            auto_laddare = Segment("Automatladdare", SegmentKlass.AUTOMATLADDARE)
            auto_laddare.set_foremal(vapen)

            self.enhetslista.legg_till_segment(auto_laddare, segment_adress)

    def koppla_bort_vapen_fran_balklege(self, segment_adress):
        enhet = self.enhetslista.get_enhet(segment_adress).segment
        segment : Segment = self.enhetslista.get_segment(segment_adress)
        tyngd = segment.tyngd

        if segment.klassificering != SegmentKlass.VAPEN_BALKLEGE:
            return -1
        namn = BALKLEGE_NAMN[segment.tyngd]
        vapen = segment.foremal
        self.justera_inventarium(-vapen.otymplighet)

        enhet : Enhet = self.enhetslista.get_enhet(segment_adress)

        segment = enhet.segment 

        for segment in segment.copy():
            if segment.foremal == vapen:
                self.inventarium.justera_inventarium(-segment.foremal.otymplighet)
                enhet.segment.remove(segment)

            if segment.klassificering == SegmentKlass.AMMUNITIONSFORVAR:
                if segment.foremal.associerat_vapen == vapen:
                    self.inventarium.justera_inventarium(-segment.foremal.otymplighet)
                    enhet.segment.remove(segment)

        segment_fritt = Segment(namn, SegmentKlass.FRITT_BALKLEGE, tyngd)

        self.enhetslista.legg_till_segment(segment_fritt, segment_adress)

    def koppla_system_till_balklege(self, system : System, segment_adress):
        
        system_balk : Segment = self.enhetslista.get_segment(segment_adress)

        if system.tyngd != None and system_balk.tyngd != system.tyngd:
            return -1
        
        if system_balk.klassificering != system.forutsattning:
            return -1
        
        self.justera_inventarium(system.otymplighet)

        if system.tyngd == None:
            system_balk.add_system(system)
            
        else:
            system_balk.set_namn(system.namn)
            system_balk.set_foremal(system)
            system_balk.add_system(system)
            system_balk.klassificering = SegmentKlass.SYSTEM_BALKLEGE
            system_balk.add_roterbar(segment_adress.omrade)

    def koppla_bort_system_fran_segment(self, system_index, segment_adress):
        segment : Segment = self.enhetslista.get_segment(segment_adress)
        
        system = segment.ta_bort_system(system_index)
        
        if system == segment.foremal:
            namn = BALKLEGE_NAMN[segment.tyngd]
            tyngd = segment.tyngd
            self.ta_bort_enskillt_segment(segment_adress)
            segment_fritt = Segment(namn, SegmentKlass.FRITT_BALKLEGE, tyngd)
            self.enhetslista.legg_till_segment(segment_fritt, segment_adress)
        
    def koppla_pansar_till_enhet(self, ny_pansar : Pansar, segment_adress):
        enhet : Enhet = self.enhetslista.get_enhet(segment_adress)
        gammal_pansar = enhet.pansar
        enhet.set_pansar(ny_pansar)
        enhet.legg_pa_pansar()
        self.justera_inventarium(ny_pansar.otymplighet - gammal_pansar.otymplighet)

        return gammal_pansar

    def flytta_segment(self, position, segment_adress):
        flytta_seg = self.enhetslista.pop_segment(segment_adress)
        o = segment_adress.omrade
        e = segment_adress.enhet_index
        s = segment_adress.segment_index

        enhet : Enhet = self.enhetslista.get_enhet(segment_adress)

        maximum = len(enhet.segment)

        nytt_seg = SegmentAdress(o, e, s)

        self.enhetslista.legg_till_segment(flytta_seg, nytt_seg)


    def koppla_bort_pansar_fran_enhet(self, segment_adress):
        enhet : Enhet = self.enhetslista.get_enhet(segment_adress)
        pansar = enhet.pansar
        if pansar == None:
            return -1
        self.justera_inventarium(-pansar.otymplighet)

        enhet.set_pansar(None)
        enhet.legg_pa_pansar()
        return pansar


    def set_inkorporering(self, inkorporering, segment_adress):
        segment : Segment = self.enhetslista.get_segment(segment_adress)
        enhet : Enhet = self.enhetslista.get_enhet(segment_adress)
        if segment.tyngd != BalklegeTyngd.LETT:
            return -1

        segment.set_segment_inkorporering(inkorporering)
        enhet.legg_pa_pansar()

        
    def legg_till_balklege(self, balklege_tyngd, segment_adress):

        dict_balklege =  {
            BalklegeTyngd.LETT :    "lätt balkläge",
            BalklegeTyngd.MEDIUM :  "medium balkläge",
            BalklegeTyngd.TUNG :    "tungt balkläge", 
            }
        
        namn = dict_balklege[balklege_tyngd]

        segment = Segment(namn, SegmentKlass.FRITT_BALKLEGE, balklege_tyngd)

        if balklege_tyngd == BalklegeTyngd.LETT:
            self.enhetslista.legg_till_segment(segment, segment_adress)

        else:
            enhet = Enhet(namn, [segment], EnhetKlass.BALKLEGE)
            self.enhetslista.legg_till_enhet(enhet, segment_adress)

    def set_ammunitionsforvar(self, vapen, segment_adress):
        ammo_forvar_segment : Segment = self.enhetslista.get_segment(segment_adress)
        ammo_forvar_segment.namn = f"Ammunitionsförvar  {vapen.storlek.value} {vapen.typ.value}"
        ammo_forvar_segment.foremal.associerat_vapen = vapen

    def legg_till_ammunitionsforvar(self, segment_adress):
        ammo_forvar_segment = Segment(f"Ammunitionsförvar [blank]", SegmentKlass.AMMUNITIONSFORVAR)
        ammo_forvar = Ammunitionsforvar(f"Ammunitionsförvar", 5, 0, None)
        ammo_forvar_segment.set_foremal(ammo_forvar)
        self.justera_inventarium(ammo_forvar.otymplighet)
        self.enhetslista.legg_till_segment(ammo_forvar_segment, segment_adress)

    def legg_till_ammunition(self, antal, ammo, segment_adress):
        ammo_forvar_segment : Segment = self.enhetslista.get_segment(segment_adress)
        if ammo_forvar_segment.klassificering != SegmentKlass.AMMUNITIONSFORVAR:
            return -1

        ammo_dict = ammo_forvar_segment.foremal.ammo_dict
        associerat_vapen = ammo_forvar_segment.foremal.associerat_vapen
        if (sum(ammo_dict.values())) + antal > associerat_vapen.ammunitionsforvar_max:
            return -1
        
        if ammo in ammo_dict:
            ammo_dict[ammo] += antal
        else:
            ammo_dict[ammo] = antal


    def set_sjelvstendigt_vapen(self, vapen : Vapen, segment_adress):
        if vapen.tyngd != BalklegeTyngd.LETT: # or granater
            return -1
        segment = self.enhetslista.get_segment(segment_adress)
        segment.namn = f"{vapen.namn}, självständig"
        ammo_max = vapen.ammunitionsforvar_max//2
        vapen.ammunitionsforvar_max = ammo_max
        segment.foremal = vapen

    def legg_till_holster(self, segment_adress):
        segment = Segment(f"Hölster", SegmentKlass.HOLSTER)
        self.enhetslista.legg_till_segment(segment, segment_adress)


    def ta_bort_enskillt_segment(self, segment_adress):
        segment = self.enhetslista.get_segment(segment_adress)
        enhet : Enhet = self.enhetslista.get_enhet(segment_adress)
        if (segment.foremal != None):
            self.justera_inventarium(-segment.foremal.otymplighet)

        self.enhetslista.ta_bort_enskillt_segment(segment_adress)
        if enhet.segment == []:
            self.enhetslista.ta_bort_enskilld_enhet(segment_adress)
            return False
        else:
            return True


    def legg_till_manipulator(self, manipulator_tyngd, segment_adress):
        
        manipulator_balk : Segment = self.enhetslista.get_segment(segment_adress)

        if manipulator_tyngd != manipulator_balk.tyngd:
            return -1

        dict_balklege =  {
            BalklegeTyngd.LETT :    "lätt manipulator",
            BalklegeTyngd.MEDIUM :  "medium manipulator",
            BalklegeTyngd.TUNG :    "tungt manipulator", 
            }

        namn = dict_balklege[manipulator_tyngd]
        manipulator = Segment(namn, SegmentKlass.MANIPULATOR, manipulator_tyngd)
        self.enhetslista.legg_till_segment(manipulator, segment_adress)        


    def legg_till_ledservo(self, balklege_tyngd, roterbart_omrade, segment_adress):
        if balklege_tyngd == BalklegeTyngd.LETT:
            return -1

        ledservo = Segment("ledservo", SegmentKlass.LEDSERVO, balklege_tyngd)
        ledservo.add_roterbar(segment_adress.omrade)
        ledservo.add_roterbar(roterbart_omrade)
        self.enhetslista.legg_till_segment(ledservo, segment_adress)
        self.enhetslista.get_enhet(segment_adress).add_roterbar(segment_adress.omrade)
        self.enhetslista.get_enhet(segment_adress).add_roterbar(roterbart_omrade)
        

    def legg_till_ben(self, bentyp):
        BEN_MODIFIKATIONER = {
            BenTyper.TVABENT :              [1, 1, 1],
            BenTyper.DIGITIGRADE_TVABENT :  [1, 1.5, 0.5],
            BenTyper.FLERBENT :             [0.5, 1.5, 1],
            BenTyper.LEDADE_LARVBAND :      [1, 0.5, 1.5],
            BenTyper.SKOVELBEN :            [0.5, 1, 1.5],
            BenTyper.STABILISATORBEN :      [1.5, 1, 0.5],
        }

        _O = Omrade
        BEN_ANTAL = {
            BenTyper.TVABENT:               {_O.FRAMSIDA: 2, _O.BAKSIDA: 2, _O.HOGER_SIDA: 1, _O.VENSTER_SIDA: 1},
            BenTyper.DIGITIGRADE_TVABENT:   {_O.FRAMSIDA: 2, _O.BAKSIDA: 2, _O.HOGER_SIDA: 1, _O.VENSTER_SIDA: 1},
            BenTyper.SKOVELBEN:             {_O.FRAMSIDA: 2, _O.BAKSIDA: 2, _O.HOGER_SIDA: 1, _O.VENSTER_SIDA: 1},
            BenTyper.STABILISATORBEN:       {_O.FRAMSIDA: 2, _O.BAKSIDA: 2, _O.HOGER_SIDA: 1, _O.VENSTER_SIDA: 1},
            BenTyper.FLERBENT:              {_O.FRAMSIDA: 2, _O.BAKSIDA: 2, _O.HOGER_SIDA: 2, _O.VENSTER_SIDA: 2},
            BenTyper.LEDADE_LARVBAND:       {_O.FRAMSIDA: 2, _O.BAKSIDA: 2, _O.HOGER_SIDA: 2, _O.VENSTER_SIDA: 2},
        }        

        def ta_bort_ben():
            self.enhetslista.ta_bort_enheter(lambda k : k.klassificering == EnhetKlass.BEN)         

        def skapa_ben():
            return Enhet("Ben", [
                Segment("Lår", SegmentKlass.BEN), Segment("Smalben", SegmentKlass.BEN), Segment("Fot", SegmentKlass.BEN)], EnhetKlass.BEN)

        def skapa_larvband():
            return Enhet("Ledat larvband", [
                Segment("Lår", SegmentKlass.BEN), Segment("Nedre bottenpansar", SegmentKlass.BEN), Segment("Hjul och band", SegmentKlass.BEN)], EnhetKlass.BEN)

        ta_bort_ben()

        fabrik = skapa_larvband if bentyp == BenTyper.LEDADE_LARVBAND else skapa_ben
        
        for omrade, antal in BEN_ANTAL[bentyp].items():
            for _ in range(antal):
                self.enhetslista.legg_till_enhet(fabrik(), SegmentAdress(omrade, 0, 0))
        
        self.ben_modifikation = BEN_MODIFIKATIONER[bentyp]
        self.uppdatera_fran_karna()



class EnhetsLista:
    def __init__(self):
        self.omraden = {omrade: [] for omrade in Omrade}

    def legg_till_enhet(self, enhet, segment_adress : SegmentAdress):
        self.omraden[segment_adress.omrade].insert(segment_adress.enhet_index, enhet)

    def legg_till_segment(self, segment, segment_adress):
        self.omraden[segment_adress.omrade][segment_adress.enhet_index].legg_till_segment(segment_adress.segment_index, segment)

    def get_segment(self, segment_adress):
        return self.omraden[segment_adress.omrade][segment_adress.enhet_index].get_segment(segment_adress.segment_index)
    
    def pop_segment(self, segment_adress):
        return self.omraden[segment_adress.omrade][segment_adress.enhet_index].pop_segment(segment_adress.segment_index)

    def get_enhet(self, segment_adress):
        return self.omraden[segment_adress.omrade][segment_adress.enhet_index]
    
    def get_klassificering(self, segment_adress):
        return self.omraden[segment_adress.omrade][segment_adress.enhet_index].get_klassificering()


    def enheter(self, omrade=None):
        if omrade is not None:
            yield from self.omraden[omrade]
        else:
            for lista in self.omraden.values():
                yield from lista

    def alla_segment(self):
        for omrade, lista in self.omraden.items():
            for enhet in lista:
                for segment in enhet.segment:
                    yield omrade, enhet, segment



    def ta_bort_enheter(self, villkor):
        for omrade in self.omraden:
            self.omraden[omrade] = [k for k in self.omraden[omrade] if not villkor(k)]
    
    def ta_bort_enskilld_enhet(self, segment_adress):
        self.omraden[segment_adress.omrade].pop(segment_adress.enhet_index)

    def ta_bort_enskillt_segment(self, segment_adress):
        self.omraden[segment_adress.omrade][segment_adress.enhet_index].segment.pop(segment_adress.segment_index)


class Enhet:
    def __init__(self, namn, segment, klassificering, tyngd = None):
        self.namn = namn
        self.segment = segment
        self.pansar = Pansar("rha 5 mm", 0, 0, 0, 0)
        self.kamouflage = None
        self.klassificering = klassificering
        self.tyngd = tyngd

        # klassifikationer
        self.roterbar = set()

    def add_roterbar(self, roterbar):
        self.roterbar.add(roterbar)


    def get_segment(self, index):
        return self.segment[index]
    
    def pop_segment(self, index):
        return self.segment.pop(index)

    def get_klassificering(self):
        return self.klassificering
    
    def set_pansar(self, pansar):
        self.pansar = pansar

    def set_kamouflage(self, kamouflage):
        self.kamouflage = kamouflage

    def legg_pa_pansar(self):
        for segment in self.segment:
            if self.pansar == None:
                segment.set_rv(0, 0)
            elif segment.segmen_inkorporering == SegmentInkorporering.INTERN:
                segment.set_rv(self.pansar.rvk, self.pansar.rve)
            elif segment.segmen_inkorporering == SegmentInkorporering.DELVIS_EXTERN:
                segment.set_rv(self.pansar.rvk//2, self.pansar.rve//2)
            else:
                continue

    def legg_till_segment(self, index : int, segment):
        self.segment.insert(index, segment)
    
    
class Segment:
    def __init__(self, namn, klassificering, tyngd = None):
        self.namn = namn
        self.rvk = 0
        self.rve = 0
        self.era = False
        self.foremal = None
        self.klassificering = klassificering
        self.tyngd = tyngd
        self.system = []

        # klassifikationer
        self.segmen_inkorporering = SegmentInkorporering.INTERN
        self.roterbar = set()


    def set_foremal(self, foremal):
        self.foremal = foremal

    def set_namn(self, namn):
        self.namn = namn

    def set_rv(self, new_rvk, new_rve):
        self.rvk = new_rvk
        self.rve = new_rve

    def set_segment_inkorporering(self, segment_inkorporering):
        self.segmen_inkorporering = segment_inkorporering

    def add_roterbar(self, roterbar):
        if roterbar in self.roterbar:
            self.roterbar.remove(roterbar)
            return False
        else:
            self.roterbar.add(roterbar)
            return True

    def add_system(self, system):
        self.system.insert(0, system)
    
    def ta_bort_system(self, index):
        return self.system.pop(index)
    
