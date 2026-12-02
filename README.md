# Valos ideju zajszintmero es hangfrekvencia-elemzo
Python alkalmazas mikrofonos zajszintmereshez es hangfajlok
frekvenciaelemzesehez.

## A projekt celja es attekintese
A projekt celja, hogy egy feluleten lehessen megfigyelni az aktualis
zajszintet, megkeresni a hang dominans frekvenciajat, es visszanezni a
riasztasokat. A feldolgozas RMS-en es Hanning-ablakolt FFT-n alapul.

## Fobb funkciok
1. **Elo meres.** A program mikrofonrol olvas, kirajzolja
   a hullamformat es a spektrumot, es jelzi a hatarertek tullepeset.
2. **Bovitett elo felulet.** Mikrofonvalasztas, eltolt dB-skala,
   Peak Hold es Mely, Kozep, Magas frekvenciasavok.
3. **Offline elemzes.** MP3 es WAV fajlok zajszintje, dominans
   frekvenciaja, hullamformaja es spektruma.
4. **Riasztasi naplo es riport.** Idobelyeges CSV-bejegyzesek
   legalabb egy masodperc kulonbseggel, valamint PNG osszesito.

## Rendszerarchitektura
~~~
[Mikrofon] -> [audio_input.py] -> [signal_processor.py]
                                          |
                                          +-> [main.py: elo grafikonok]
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

A grafikus felulet az elo merest, a fajlelemzest es a riportkeszitest
inditja. Az elo meres az RMS-bol szamitott dBFS erteket 100 dB-lel tolja
el, es az eredmenyt 0-nal korlatozza alul. Ez a skala a digitalis
jelszintet mutatja. A skala nem kalibralt hangnyomasszint (dB SPL).

Az élő FFT-spektrum skálája fix −80 és 0 dBFS között. A görbe
frekvenciánkénti teljesítményátlagot mutat 250 ms-os időállandóval.


Az elo mereshez elerheto mikrofon kell. A grafikus ablakban negy ful van: Elo meres, Riasztasi naplo, MP3/WAV
elemzes es Riport. Az elo merest a Meres inditasa gombbal indithatod.
A Riasztasi naplo ful a CSV utvonalat es az utolso 200 riasztast mutatja,
a legfrissebbel kezdve. A naplo a meres kozben automatikusan frissul.
A Riport fulon az osszesito grafikon megjelenik az ablakban, es PNG
fajlba is mentheto.


- [1] Elo meres. Valassz mikrofont sorszam alapjan. A 85 dB folotti
  mereseket a program a riasztasok.csv fajlba irja.
- [2] Offline elemzes. Add meg az MP3 vagy WAV eleresi utjat. Az atlagos
  szint a teljes fajl RMS-e, a csucs a leghangosabb 2048 mintas blokk
  RMS-szintje. A program a konzolra irja a meresi eredmenyeket.
- [3] Riport. A konzolon osszesiti a naplot, a grafikont a riport.png
  fajlba menti. A naplo es a riport az aktualis munkamappaba kerul.
- [0] Kilepes.

## Mappaszerkezet
~~~
fft_hangelemzo/
|-- .gitignore
|-- AI_USAGE.md
|-- .vscode/
|   |-- launch.json
|   `-- settings.json
|-- README.md
|-- requirements.txt
`-- src/
    |-- config.py
    |-- audio_input.py
    |-- signal_processor.py
    |-- logger.py
    |-- file_analyzer.py
    |-- main.py
    `-- riport.py
~~~

