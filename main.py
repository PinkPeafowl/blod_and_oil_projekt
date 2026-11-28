from mech import *
from foremal_fabrik import *
from ammunition_fabrik import *
from gui import starta_gui
from garage import *
import customtkinter as ctk

if __name__ == "__main__":
    mech = Mech("namn") #, sty=435, fys=140, mot=140, sto=300

    garage = Garage(mech, [mech], 0)

    garage.velj_ben(BenTyper.TVABENT)
    mech.legg_till_kern_chassi()

    garage.oka_kern_grundegenskaper(10)

    mech.legg_till_ammunitionsforvar(SegmentAdress(Omrade.BAKSIDA, 0, 0))
    vapen = skapa_vapen_fran_id("kanon_105")
    mech.set_ammunitionsforvar(vapen, SegmentAdress(Omrade.BAKSIDA, 0, 0))

    garage.fyll_pa_ammunition(5, AmmunitionsTyp.PATRON, PatronTyp.PANSAR_PROJEKTIL, KaliberStorlek.KALIBER_105, SegmentAdress(Omrade.BAKSIDA, 0, 0))
    garage.fyll_pa_ammunition(5, AmmunitionsTyp.PATRON, PatronTyp.SPRENG_PROJEKTIL, KaliberStorlek.KALIBER_105, SegmentAdress(Omrade.BAKSIDA, 0, 0))

    starta_gui(garage)



# TODO:
# Lägg till aktiv kammo och passivt kammo

# MechbladVY: 
#   oka_kern_grundegenskaper
#   Över och under varje grundegenskap för kalibrering av chassikerna

# Sälj, knapp någonstans i förvar för att sälja föremål

# GUI, markera vald föremål när man kopplar föremål
# GUI markera valt segment när man klickat på välj segment

# pengar investerade i mech, [chassi, pansar, vapen (+ ammo), system]

# TODO:
# REFACTORING

# Refactoring, fixa callback funktioner för FA och inventarium så legetim mech m.m. kan lättare beräknas
# Skriv om gui som visar knapparna för garaget, helt åt helvette, bör inte iterera över en statisk 
# TYNGD dict istället iterera över respektive klass, t.ex. ben eller liknande.
# Lätt ledservo finns fortfarande men bör tas bort (regeltekniskt finns det inte längre)
# flytta upp/ner ändrar inte den "valda_segmentet" för display vid uppdateringen

# TODO:
# BUGGAR:
# 
# multiplikation med 0.5 för ben_modifikationer innebär att grundegenskapen blir ett floattal, INTE BRA
# Rök, bränsle och laser är fucked i foremal_fabriken
# Alla pengar och otympligheter
# Roterbar är fucked, symptom på den klantiga append systemet, finns säkert någon elegant lösning på det, 
# Fixa så, när man lägger till ammo så hamnar dom i dictionaryn istället för seperata segment av dictionaryn
# Skapa en radio-dial som bestämmer hur mycket av ammunitionen som läggs till