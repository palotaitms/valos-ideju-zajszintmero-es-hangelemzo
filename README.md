# Valós idejű zajszintmérő és hangfrekvencia-elemző

Python alkalmazás mikrofonos zajszintméréshez és hangfájlok
frekvenciaelemzéséhez.

## A projekt célja és áttekintése

A projekt célja, hogy egy felületen lehessen megfigyelni az aktuális
zajszintet, megkeresni a hang domináns frekvenciáját, és visszanézni a
riasztásokat. A feldolgozás RMS-en és Hanning-ablakolt FFT-n alapul.

## Főbb funkciók

1. **Élő mérés.** A program mikrofonról olvas, kirajzolja
   a hullámformát és a spektrumot, és jelzi a határérték túllépését.
2. **Bővített élő felület.** Mikrofonválasztás, eltolt dB-skála,
   Peak Hold és Mély, Közép, Magas frekvenciasávok.
3. **Offline elemzés.** MP3 és WAV fájlok zajszintje, domináns
   frekvenciája, hullámformája és spektruma.
4. **Riasztási napló és riport.** Időbélyeges CSV-bejegyzések
   legalább egy másodperc különbséggel, valamint PNG összesítő.

## Rendszerarchitektúra

~~~
[Mikrofon] -> [audio_input.py] -> [signal_processor.py]
                                          |
                                          +-> [main.py: élő grafikonok]
                                          |
                                          +-> [logger.py] -> [riasztasok.csv]
                                                                     |
                                                                     v
                                                              [riport.py]
                                                                     |
                                                                     v
                                                              [PNG riport]

[MP3 vagy WAV] -> [file_analyzer.py] -> [Statikus grafikon]
~~~

A grafikus felület az élő mérést, a fájlelemzést és a riportkészítést
indítja. Az élő mérés az RMS-ből számított dBFS értéket 100 dB-lel tolja
el, és az eredményt 0-nál korlátozza alul. Ez a skála a digitális
jelszintet mutatja. A skála nem kalibrált hangnyomásszint (dB SPL).

Az élő FFT-spektrum skálája fix −80 és 0 dBFS között. A görbe
frekvenciánkénti teljesítményátlagot mutat 250 ms-os időállandóval.

Az élő méréshez elérhető mikrofon kell. A grafikus ablakban négy fül van: Élő mérés, Riasztási napló, MP3/WAV
elemzés és Riport. Az élő mérést a Mérés indítása gombbal indíthatod.
A Riasztási napló fül a CSV útvonalat és az utolsó 200 riasztást mutatja,
a legfrissebbel kezdve. A napló a mérés közben automatikusan frissül.
A Riport fülön az összesítő grafikon megjelenik az ablakban, és PNG
fájlba is menthető.

- [1] Élő mérés. Válassz mikrofont sorszám alapján. A 85 dB fölötti
  méréseket a program a riasztasok.csv fájlba írja.
- [2] Offline elemzés. Add meg az MP3 vagy WAV elérési útját. Az átlagos
  szint a teljes fájl RMS-e, a csúcs a leghangosabb 2048 mintás blokk
  RMS-szintje. A program a konzolra írja a mérési eredményeket.
- [3] Riport. A konzolon összesíti a naplót, a grafikont a riport.png
  fájlba menti. A napló és a riport az aktuális munkamappába kerül.
