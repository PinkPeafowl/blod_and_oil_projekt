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

    starta_gui(garage)



# TODO:

# pengar investerade i mech, [chassi, pansar, vapen (+ ammo), system]
# Stor funkiton för ar_kalibrerad, som kollar flera olika saker; Otymplighet < max, kärnvärde kalibrerad, pengar > 0 m.m.


# TODO:
# REFACTORING

# Refactoring, fixa callback funktioner för FA och inventarium så legetim mech m.m. kan lättare beräknas
# Skriv om gui som visar knapparna för garaget, helt åt helvette, bör inte iterera över en statisk 
# TYNGD dict istället iterera över respektive klass, t.ex. ben eller liknande.
# Lätt ledservo finns fortfarande men bör tas bort (regeltekniskt finns det inte längre)
# flytta upp/ner ändrar inte den "valda_segmentet" för display vid uppdateringen
# Alla funktioner som är uppdelade i två, t.ex. sänk/höj X bör ändras till en funktion som tar en parameter, t.ex. ändra_kern_grundegenskaper(justering: int)
# Ändra namn på "lägg till roterbar" den bör ändras till justera eller liknande då du nu tar bort en rotation om man "lägger till något" som redan finns


# TODO:
# BUGGAR:
# 
# Rök, bränsle och laser är fucked i foremal_fabriken
# Alla pengar och otympligheter
# Fixa så, när man lägger till ammo så hamnar dom i dictionaryn istället för seperata segment av dictionaryn
#   Skapa en radio-dial som bestämmer hur mycket av ammunitionen som läggs till


# TODO:
# I mån av tid:
# Lägg till aktiv kammo och passivt kammo
# GUI, markera vald föremål när man kopplar föremål
# GUI markera valt segment när man klickat på välj segment
