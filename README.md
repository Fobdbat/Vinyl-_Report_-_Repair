# Vinyl Report & Repair 1.2.1

(Codi intern: `premaster`. Executable: `VinylReportRepair.exe`.)

Anàlisi i reparació de premàster per a vinil. Windows 7, 8, 10 i 11 de **64 bits**.

## Flux de treball (5 pestanyes)

1. **Temes** — Obrir un projecte de VinylTracklist (`.vtracklist`) o arrossegar els WAV a la cara A i B. Els nous van al final de la cara, ordenats alfabèticament entre ells; si la cara és buida, queda tota en ordre alfabètic. ▲ ▼ per canviar l'ordre. L'ordre importa: el final de cada cara (diàmetre interior) és més exigent. Botó **Analitzar**.
2. **Anàlisi** — Informe inicial en castellà o anglès (*Informe técnico de premasterizado para vinilo* / *Vinyl Premastering Technical Report*): resum executiu, taula per tema amb colors, gràfics de loudness i crest, diagnòstic global, què ajustar a cada tema i com lliurar els WAV. Exportable a PDF.
3. **Reparació** — Proposta marcada segons l'anàlisi (declip, mono en graves, de-esser), editable tema a tema. A la columna **Punts «s»** hi ha, per a cada tema, la llista de «s» que tractarà el de-esser: es poden escoltar (botó *Escolta*) i desmarcar les que no s'han de corregir. Ajustos: pic real objectiu (headroom, −3 dBTP), objectiu del de-esser (−9 dB), tall del mono en graves (150 Hz), bits de sortida (*igual que l'original* o 24), carpeta de sortida. Botó **Reparar**.
4. **Resultat i escolta A/B** — Informe de reparació (abans/després, què s'ha fet, què no s'ha pogut fer, veredicte *Apto / Apto con reservas / No apto*) i reproductor A/B: original i reparat sincronitzats, canvi instantani al mateix punt, opció d'igualar nivell per sentir només el processament. Tecles: espai, A, B.
5. **Comparar versions** — Dos WAV qualssevol (p. ex. màster de vinil i de CD): mesures de tots dos, test d'anul·lació (alineació automàtica, ajust de guany, residu), MD5 de les mostres i comparació byte a byte. Informe PDF.

**Idioma dels informes**: desplegable «Idioma de l'informe» a les pestanyes Anàlisi, Resultat i Comparar (castellà o anglès). Afecta la vista prèvia i el PDF exportat; la interfície continua en català.

Els llindars i objectius es poden canviar a *Eines › Llindars i objectius*. La configuració es desa a `%APPDATA%\VinylReportRepair` (la primera vegada es llegeix la de la versió anterior, si n'hi ha).

## Mesures

- Loudness integrat ITU-R BS.1770-4 (validat amb pyloudnorm i FFmpeg: diferència ≤ 0,05 LU)
- Pic real amb sobremostreig ×4 (×2 a 88,2/96 kHz) (validat amb FFmpeg: ≤ 0,03 dB)
- Clipping: mostres en trams plans (3 o més mostres idèntiques al màxim) i mostres a fons d'escala
- Crest factor (pic de mostra − RMS)
- Correlació L/R i energia Side/Mid per sota de 150 Hz
- Sibilància (des de la 1.2): es detecten les «s» una a una. Una «s» és un esclat curt (< 400 ms), sense to, on l'energia de 5–9 kHz supera el cos del so (0,5–4 kHz) en aquell mateix instant. Es descarten els sons amb to (trompeta, notes agudes, buscats des de 4 kHz), els sostinguts (plats, cues) i els que tenen més energia per sobre de 10 kHz que a 5–9 kHz (charleston). El valor és el de la «s» més forta respecte de la mescla dels ±1 s que l'envolten, de manera que no depèn del volum ni de la dinàmica del tema. L'informe diu en quin instant és (amb dècimes de segon), per anar-la a escoltar. La referència no baixa mai de 10 dB per sota de les parts fortes del tema, perquè en un passatge gairebé buit una consonant no sembli enorme.

## Reparació

- **Declip**: interpolació cúbica local, màxim +3 dB sobre el tram pla; trams de més de 48 mostres no es toquen.
- **Mono en graves**: passaaltes Butterworth de 4t ordre i fase zero només al canal Side (el Mid no es toca).
- **De-esser**: banda partida 5–9 kHz de fase zero, amb objectiu en dB (màx. 12 dB de reducció). Des de la 1.2 només actua sobre les «s» detectades: a més d'uns 50 ms de qualsevol «s», el so queda intacte (la trompeta i els plats no s'apaguen).
- **Headroom**: guany uniforme per a tot el disc fins al pic real objectiu (balanç entre temes intacte). Només baixa, mai no puja.
- **Sortida**: enter amb dither TPDF. Els temes sense cap canvi es copien bit a bit.
- Els **originals no es modifiquen mai**. La carpeta de sortida no pot ser la dels originals.

## Generar l'executable

### Opció A — GitHub

1. Crear un repositori nou (p. ex. `Fobdbat/VinylPremaster`) i pujar-hi el contingut d'aquesta carpeta.
2. La web de GitHub no puja la carpeta `.github`: a *Actions*, clicar **set up a workflow yourself**, enganxar-hi el contingut de `.github/workflows/build-windows.yml` i fer *Commit changes*.
3. Quan acabi (uns 10 minuts), a *Artifacts* descarregar `VinylReportRepair-windows-x64`.

### Opció B — en un PC amb Windows de 64 bits

1. Instal·lar Python 3.8.10 de 64 bits («Windows installer (64-bit)»).
2. Doble clic a `build_windows.bat`.

El resultat és una **carpeta** `VinylReportRepair` amb `VinylReportRepair.exe` a dins (no un sol fitxer: així arrenca ràpid malgrat numpy i scipy). Per instal·lar-lo en un altre ordinador, es copia la carpeta sencera.

## Limitacions conegudes

- Els WAV processats no conserven blocs de metadades addicionals (bext, iXML…). Les còpies idèntiques sí.
- Les xifres de sibilància i graves segueixen la definició d'aquest programa; poden no coincidir exactament amb informes fets amb altres eines.
- El detector de «s» s'ha ajustat amb pocs temes reals (jazz vocal dels anys 50). En mescles molt denses, una «s» que quedi per sota del cos del so pot passar desapercebuda; i un cop d'escombreta o de charleston curt i fosc encara es podria confondre amb una «s». Per això l'informe diu «comprovar escoltant». Els llindars (−7 / −3 dB) es poden canviar a *Eines › Llindars i objectius*.
- La qualitat del de-esser i del declip s'ha de jutjar d'oïda: per això hi ha l'escolta A/B.

## Canvis

- **1.2.1** — Annex «Punts a escoltar abans de reparar» a l'informe d'anàlisi (cada «s» que tractaria el de-esser, amb minut, segon i nivell). A la pestanya Reparació, columna «Punts «s»»: llista de punts amb botó *Escolta* (3 s al voltant del punt) i casella per desmarcar els que no s'han de corregir; el de-esser no els toca i l'informe de reparació ho indica. Una «s» mantinguda a petició ja no fa que el tema surti «No apte», sinó «Amb reserves». Referència de sibilància amb sostre (−10 dB respecte de les parts fortes), instants amb dècimes, signe + als valors positius i nota «— = cap «s» detectada».
- **1.2** — Sibilància nova per esdeveniments (menys falsos positius amb trompeta, plats i temes dinàmics) i de-esser que només toca les «s». «Fora de fase» només amb correlació negativa; si no, «greus oberts». El diagnòstic global ja no diu «màster per a digital» per un sol tema per sobre de −12 LUFS.
- **1.1** — Informes en castellà o anglès, nom «Vinyl Report & Repair», els WAV nous van al final de la cara.

## Proves

```
python -m unittest discover -s tests -p "test_*.py"
```
