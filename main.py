from mech import *
from ammunition_fabrik import *
from gui import starta_gui
from garage import *
import customtkinter as ctk

if __name__ == "__main__":
    mech = Mech("namn") #, sty=435, fys=140, mot=140, sto=300

    garage = Garage(mech, [mech], 0)

    garage.velj_ben(BenTyper.TVABENT)
    mech.legg_till_kern_chassi()

    garage.kop_balklege(BalklegeTyngd.MEDIUM, SegmentAdress(Omrade.FRAMSIDA, 0 ,3))

    garage.kop_vapen('kanon_105')
    garage.kop_system('tvaplansstabilisator')
    garage.kop_system('laseravstandsmatare')


    starta_gui(garage)

# TODO:
# REFACTORING

# Skriv om gui som visar knapparna för garaget, helt åt helvette, bör inte iterera över en statisk 
# TYNGD dict istället iterera över respektive klass, t.ex. ben eller liknande.
# Lätt ledservo finns fortfarande men bör tas bort (regeltekniskt finns det inte längre)
#
#  flytta upp/ner ändrar inte den "valda_segmentet" för display vid uppdateringen
# 
# Alla funktioner som är uppdelade i två, t.ex. sänk/höj X bör ändras till en funktion som tar en parameter, t.ex. ändra_kern_grundegenskaper(justering: int)
# Ändra namn på "lägg till roterbar" den bör ändras till justera eller liknande då du nu tar bort en rotation om man "lägger till något" som redan finns
# Ändra namn på "fyll på ammunition"
# Ändra så "ta bort segment" knappen är disabled för alla semgne tsom inte får tas bort

# TODO:
# kolla alla system
# Stresstesta, vi har varit väldigt generösa

# TODO:
# BUGGAR:

# Alla pengar och otympligheter
# Koppla_bort är skummt, att koppla bort ett vapen måste ta bort alla dess system först
# Att ta bort ett segment måste ta bort alla system och alla vapen
# Medium/tunga vapen kan inte tas bort direkt utan måste kopplas bort sedan tas bort manuellt då adressen förändras då man lägger till ammoförvar och autoloader
# Att du ska kunna "sälja", allting
# Närstridsvapen fungerar inte
# Lägg till så man ser vikt av varje föremål, vapen och system
# Lägg till "verklig" statestik, höjd och vikt utifrån STO t.ex.
# Fixa så ammo läggs till med en viss "mängd" vald av spelaren, denna mängd KAN vara negativ vilket är hur man säljer ammo från ett ammuförvar

# TODO:
# I mån av tid:

# Lägg till aktiv kammo och passivt kammo

# pengar investerade i mech, [chassi, pansar, vapen (+ ammo), system]
# Grupper, återimplementera, om det finns fler i en "stapel" så tar man den översta, därefter ritas den upp som två olika

# Just nu är system-förutsättningar inte korrekt, system med Enhets-förutsättningar fungerar inte, t.ex. 

# GUI, markera vald föremål när man kopplar föremål
# GUI markera valt segment när man klickat på välj segment

