# AI használati nyilatkozat 

**Projekt neve** - Valós idejű zajszintmérő és hangfrekvencia-elemző

## Az AI használatának áttekintése

A projektet mi terveztük és állítottuk össze: mi adtuk meg a feladatokat,
a mérési paramétereket és a kívánt funkciókat, és mi ellenőriztük az
eredményeket. Segédeszközként a ChatGPT-t használtuk leginkább, amely a
moduláris kód kidolgozásában segített.

## Részletes kimutatás fejlesztési lépésenként

### 1. Projekt alapok

- **Használt AI-eszköz** - ChatGPT, Gemini, Claude
- **Fontosabb kérések** - ASCII architektúraábra és mappaszerkezet a README-ben.
  A dokumentáció tagolása a miniSIEM példa alapján.
- **Kapott eredmény** - Négy alapfájl, a jelenlegi futtatási lépések és a
  tervezett modulok adatfolyamának bemutatása.
- **Ellenőrzés** - Mind a négy alapfájl ASCII karakterkészletet használ.

### 2. Konfiguráció és hardver bemenet

Az általunk megadott mérési paraméterek és a sorszám alapú mikrofonválasztás
az audio_input.py és config.py modulokba kerültek, az AI segítségével.

### 3. Jelfeldolgozó motor

A meglévő NumPy RMS és Hanning-ablakolt FFT számítást a SignalProcessor
osztályba szerveztük át. Kéréseinkre került bele az eltolt dB-skála, a Peak
Hold érték és a három frekvenciasáv teljesítménye.

### 4. CSV eseménynaplózás

Az időbélyeges napló, a küszöbérték ellenőrzése és az egy másodperces
naplózási korlátozás a NoiseLogger osztályba került. A működést mi
ellenőriztük.

### 5. Offline fájlelemzés

Az AI segítségével készült el a librosa bemenet, a fájl- és blokk-RMS
számítás, valamint a hullámforma- és spektrumgrafikon MP3 és WAV fájlokhoz.

### 6. Főmenü, élő felület és riport

A modulokat a konzolos főmenübe kötöttük össze, és elkészült az élő
grafikonok és a pandas alapú PNG riport.
