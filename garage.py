from enum import Enum

from mech import *
from foremal import *
from foremal_fabrik import *
from ammunition_fabrik import skapa_ammunition, tillgangliga_specialtyper
from chassikerna import KALIBRERING_TOTALKOSTNAD

KERN_VERDE = 700000

BALKLEGE_KOSTNAD = {
    BalklegeTyngd.LETT : 15000,
    BalklegeTyngd.MEDIUM : 100000,
    BalklegeTyngd.TUNG : 400000
}

LEDSERVO_KOSTNAD = {
    BalklegeTyngd.LETT : 0,
    BalklegeTyngd.MEDIUM : 60000,
    BalklegeTyngd.TUNG : 280000
}

ROTATIONS_KOSTNAD  = {
    BalklegeTyngd.LETT : 7500,
    BalklegeTyngd.MEDIUM : 70000,
    BalklegeTyngd.TUNG : 180000
}

MANIPULATOR_KOSTNAD = {
    BalklegeTyngd.LETT : 30000,
    BalklegeTyngd.MEDIUM : 150000,
    BalklegeTyngd.TUNG : 400000
}
KAMOUFLAGE_KOSTNAD = {
    KamouflageTyper.PASSIVT : 20000,
    KamouflageTyper.AKTIVT : 190000,
    KamouflageTyper.MOTIVLACKERING : 0
}

class KamouflageTyper(Enum):
    PASSIVT = 1
    AKTIVT = 2
    MOTIVLACKERING = 3


class ForvarTyp(Enum):
    VAPEN = 1
    SYSTEM = 2
    PANSAR = 3

class Garage:
    def __init__(self, aktiv_mech, mechs, pengar):
        self.mechs = mechs
        self.pengar = pengar
        self.aktiv_mech : Mech = aktiv_mech
        self.forvar = {
            ForvarTyp.VAPEN :  [],
            ForvarTyp.SYSTEM : [],
            ForvarTyp.PANSAR : [],
        }

    def justera_pengar(self, pengar):
        self.pengar += pengar

    def kalibrera_kern_egenskap(self, grundegenskap, ny_justering):
        karna = self.aktiv_mech.karna
        gammal_justering = karna.justeringar[grundegenskap]

        if ny_justering not in KALIBRERING_TOTALKOSTNAD:
            return -1

        kostnadsskillnad = (
            KALIBRERING_TOTALKOSTNAD[ny_justering]
            - KALIBRERING_TOTALKOSTNAD[gammal_justering]
        )

        self.aktiv_mech.kalibrera_kern_egenskap(grundegenskap, ny_justering)
        self.justera_pengar(-kostnadsskillnad * 1000)

        return kostnadsskillnad

    def justera_kern_grundegenskaper(self, justera):
        kern_varde = self.aktiv_mech.karna.x
        kern_varde += justera
        
        self.aktiv_mech.set_kern_egenskaper(kern_varde)
        self.justera_pengar(-justera*KERN_VERDE)
        
        
    def kop_system(self, system_id):
        system : System = skapa_system_fran_id(system_id)
        self.justera_pengar(-system.kostnad)
        self.forvar[ForvarTyp.SYSTEM].append(system)

    def kop_vapen(self, vapen_id):
        vapen : Vapen = skapa_vapen_fran_id(vapen_id)
        self.justera_pengar(-vapen.kostnad)
        self.forvar[ForvarTyp.VAPEN].append(vapen)

    def tillganglig_ammunition(self, segment_adress):
        seg : Segment = self.aktiv_mech.enhetslista.get_segment(segment_adress)
        if seg.klassificering != SegmentKlass.AMMUNITIONSFORVAR:
            return -1
        
        vapen = seg.foremal.associerat_vapen
        max_forvar = seg.foremal.associerat_vapen.ammunitionsforvar_max
        nuvarande_forvar = sum(v for v in seg.foremal.ammo_dict.values())
        full = nuvarande_forvar >= max_forvar
        # Fixa full
        return (tillgangliga_specialtyper(vapen.typ, vapen.storlek), vapen.typ, vapen.storlek)

    def legg_till_kamouflage(self, typ, segment_adress):
        enhet : Enhet = self.aktiv_mech.get_enhet(segment_adress)
        enhet.set_kamouflage(typ)
        self.justera_pengar(-KAMOUFLAGE_KOSTNAD[typ])

    def ta_bort_kamouflage(self):
        enhet : Enhet = self.aktiv_mech.get_enhet(segment_adress)
        enhet.set_kamouflage(None)
        self.justera_pengar(KAMOUFLAGE_KOSTNAD[enhet.kamouflage])

    def legg_till_ammunitionsforvar(self, segment_adress):
        self.aktiv_mech.legg_till_ammunitionsforvar(segment_adress)

    def fyll_pa_ammunition(self, antal, typ, specialtyp, storlek, segment_adress):
        ammo_dict = self.aktiv_mech.enhetslista.get_segment(segment_adress).foremal.ammo_dict
        associerat_vapen = self.aktiv_mech.enhetslista.get_segment(segment_adress).foremal.associerat_vapen
        
        if (sum(ammo_dict.values())) + antal > associerat_vapen.ammunitionsforvar_max or (sum(ammo_dict.values())) + antal < 0:
            return -1
        
        for ammo, _ in ammo_dict.items():
            if ammo.typ == typ and ammo.specialtyp == specialtyp and ammo.storlek == storlek:
                ammo_dict[ammo] += antal
                self.justera_pengar(-(ammo.kostnad * antal))
                if ammo_dict[ammo] == 0:
                    del ammo_dict[ammo]
                return
        
        ammo = skapa_ammunition(typ, specialtyp, storlek)
        self.aktiv_mech.legg_till_ammunition(antal, ammo, segment_adress)
        self.justera_pengar(-(ammo.kostnad * antal))

    def kop_pansar(self, typ, tjocklek):
        pansar = skapa_pansar(typ, tjocklek)
        self.forvar[ForvarTyp.PANSAR].append(pansar)
        self.justera_pengar(-pansar.kostnad)

    def justera_era(self, segment_adress):
        segment = self.aktiv_mech.enhetslista.get_segment(segment_adress)
        if segment.era == False:
            segment.era = True
            self.justera_pengar(-8500)
        else:
            segment.era = False
            self.justera_pengar(8500)

    def selj_fran_garage(self, typ, index):
        foremal : Foremal = self.forvar[typ].pop(index)
        self.justera_pengar(foremal.kostnad)

    def koppla_foremal(self, typ, index, segment_adress):
        if segment_adress == -1:
            self.selj_fran_garage(typ, index)
            return 

        foremal : Foremal = self.forvar[typ].pop(index)
        
        if typ == ForvarTyp.VAPEN:
            if self.aktiv_mech.enhetslista.get_segment(segment_adress).klassificering == SegmentKlass.HOLSTER:
                self.aktiv_mech.set_sjelvstendigt_vapen(foremal, segment_adress)
            
            elif self.aktiv_mech.enhetslista.get_segment(segment_adress).klassificering == SegmentKlass.AMMUNITIONSFORVAR:
                self.aktiv_mech.set_ammunitionsforvar(foremal, segment_adress)
                self.forvar[typ].insert(index, foremal)
            
            else:
                self.aktiv_mech.koppla_vapen_till_balklege(foremal, segment_adress)
            

        elif typ == ForvarTyp.SYSTEM:
            self.aktiv_mech.koppla_system_till_balklege(foremal, segment_adress)

        elif typ == ForvarTyp.PANSAR:
            ersatt_pansar = self.aktiv_mech.koppla_pansar_till_enhet(foremal, segment_adress)
            self.forvar[ForvarTyp.PANSAR].append(ersatt_pansar)


        else:
            return -1
    
    def velj_ben(self, bentyp):
        self.aktiv_mech.legg_till_ben(bentyp)

    def koppla_bort_vapen(self, segment_adress):
        segment : Segment = self.aktiv_mech.enhetslista.get_segment(segment_adress)
        foremal = segment.foremal
        self.aktiv_mech.koppla_bort_vapen_fran_balklege(segment_adress)
        self.forvar[ForvarTyp.VAPEN].append(foremal)
    

    def koppla_bort_system(self, system_index, segment_adress):
        segment : Segment = self.aktiv_mech.enhetslista.get_segment(segment_adress)
        foremal = segment.system[system_index]
        self.aktiv_mech.koppla_bort_system_fran_segment(system_index, segment_adress)
        self.forvar[ForvarTyp.SYSTEM].append(foremal)

    def koppla_bort_fran_enhet(self, segment_adress):
        enhet : Enhet = self.aktiv_mech.koppla_bort_pansar_fran_enhet(segment_adress)

    def legg_till_holster(self, segment_adress):    
        self.aktiv_mech.legg_till_holster(segment_adress)

    def ta_bort_segment(self, segment_adress):
        seg : Segment = self.aktiv_mech.enhetslista.get_segment(segment_adress)
        ta_ej_bort = (SegmentKlass.BEN, SegmentKlass.MOTOR, SegmentKlass.SENSORER, SegmentKlass.DATA_KERNA, SegmentKlass.COCKPIT,
                        SegmentKlass.BRENSLESYSTEM, SegmentKlass.KYLSYSTEM)

        if seg.klassificering in ta_ej_bort:
            return -1

        enume = len(seg.system)
        for i in range(enume):
            self.koppla_bort_system(0, segment_adress)

        
        if seg.klassificering == SegmentKlass.VAPEN_BALKLEGE:
            self.koppla_bort_vapen(segment_adress)
        
        kostnad_matris = {
            SegmentKlass.FRITT_BALKLEGE : BALKLEGE_KOSTNAD,
            SegmentKlass.VAPEN_BALKLEGE : BALKLEGE_KOSTNAD,
            SegmentKlass.SYSTEM_BALKLEGE : BALKLEGE_KOSTNAD,
            SegmentKlass.MANIPULATOR : MANIPULATOR_KOSTNAD,
            SegmentKlass.LEDSERVO : LEDSERVO_KOSTNAD
        }
        #print(seg.klassificering, kostnad_matris.keys())
        if seg.klassificering in kostnad_matris.keys():
            self.justera_pengar(kostnad_matris[seg.klassificering][seg.tyngd])
        self.aktiv_mech.ta_bort_enskillt_segment(segment_adress)

    def kop_balklege(self, balklege_tyngd, segment_adress):
        self.aktiv_mech.legg_till_balklege(balklege_tyngd, segment_adress)
        self.justera_pengar(-BALKLEGE_KOSTNAD[balklege_tyngd])


    def kop_manipulator(self, manipulator_tyngd, segment_adress):
        self.aktiv_mech.legg_till_manipulator(manipulator_tyngd, segment_adress)
        self.justera_pengar(-MANIPULATOR_KOSTNAD[manipulator_tyngd])


    def kop_ledservo(self, balklege_tyngd, roterbart_omrade, segment_adress):
        self.aktiv_mech.legg_till_ledservo(balklege_tyngd, roterbart_omrade, segment_adress)
        self.justera_pengar(-LEDSERVO_KOSTNAD[balklege_tyngd])

    def kop_arm(self, balklege_tyngd, roterbart_omrade, segment_adress):
        self.kop_balklege(balklege_tyngd, segment_adress)
        self.kop_ledservo(balklege_tyngd, roterbart_omrade, segment_adress)
        self.kop_manipulator(balklege_tyngd, SegmentAdress(segment_adress.omrade, segment_adress.enhet_index, 1))

    def set_inkorporering(self, inkorporering, segment_adress):
        self.aktiv_mech.set_inkorporering(inkorporering, segment_adress)

    def legg_till_roterbar(self, roterbart_omrade, segment_adress):
        seg : Segment = self.aktiv_mech.enhetslista.get_segment(segment_adress)
        tyngd = seg.tyngd
        
        if tyngd != BalklegeTyngd.LETT:
            enh : Enhet = self.aktiv_mech.enhetslista.get_enhet(segment_adress)
            enh.add_roterbar(roterbart_omrade)
        
        self.justera_pengar(-ROTATIONS_KOSTNAD[tyngd]) if seg.add_roterbar(roterbart_omrade) else self.justera_pengar(ROTATIONS_KOSTNAD[tyngd])
