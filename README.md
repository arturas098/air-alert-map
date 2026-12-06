# Oro pavojus · Baltija (air-alert-map)

Tamsus, eskizo stiliaus žemėlapis, rodantis oficialius valstybinius įspėjimus: **oro pavojus (karas)** ir **stichija / tarša** Lietuvoje, Latvijoje, Estijoje, Suomijoje, Lenkijoje ir **Ukrainoje (sričių lygiu)**. Karaliaučius rodomas: orai iš Rosgidrometo, oro grėsmė netiesiogiai (Chrabrovo oro uosto apribojimai, TASS/RIA). Baltarusija ir Rusija piešiamos kaip kontekstas, bet neturi viešų šaltinių, todėl jų įspėjimai nerodomi.

![desktop](docs/screenshot-desktop.png)

## Kaip atrodo
- Juoda–balta „pieštuko“ stilistika: vandens linijos aplink krantus, keliai, geležinkeliai, upės, ežerai su štrichais, regionų ribos punktyru, dvigubos sienų linijos.
- Šalis su pavojumi: permatomas spalvotas užpildas su štrichais ir šviečiantis kontūras (raudonas pulsuoja).
- Langeliai užapvalintais kampais: spalvotas kraštas, permatomas vidus, pavojaus lygis, tipas (✈ oro grėsmė / ☂ stichija / ☣ tarša), tekstas, šaltinis, laikas.

| Lygis | Spalva | Reikšmė |
|---|---|---|
| `red` | raudona | Oro pavojus / pavojingas reiškinys, slėptis |
| `yellow` | geltona | Tikėtinas pavojus / įspėjimas |
| `white` | balta | Aktyvių pavojų nėra (šaltinis veikia) |
| `none` | pilka | Nenustatyta: nėra duomenų arba šaltinis nepasiekiamas |

## Struktūra
```
index.html              ← SUBUILDINTAS, savarankiškas (veikia offline), atsidaryk naršyklėje
web/src.html            ← šaltinis: UI, stiliai, žemėlapio logika
data/map.topo.json      ← žemėlapio geometrija (Natural Earth 10m, apkarpyta)
data/alerts.example.json← duomenų formato pavyzdys
vendor/                 ← d3 v7, topojson-client (be CDN)
tools/build.py          ← src.html + vendor + data → index.html
tools/build_map.sh      ← perkuria map.topo.json iš Natural Earth
docs/                   ← šaltiniai, architektūra, ekrano nuotraukos
```

## TV puslapis (`tv.html`)
`https://arturas098.github.io/air-alert-map/tv.html` – tas pats žemėlapis 1920×1080 TV ekranui (Android TV / Home Assistant):
be mygtukų ir Demo, duomenys kas 20 s, didelė Lietuvos kortelė, fone LRT Radijas (HLS, silpniausias variantas, tik garsas).
Jei naršyklė neleidžia groti automatiškai, rodomas mygtukas – užtenka vieno pulto **OK**. Srautui nutrūkus jungiamasi iš naujo kas 10 s.
Ekranas laikomas įjungtas (Wake Lock API).

| Parametras | Reikšmė |
|---|---|
| `?vol=0.6` | garsumas 0–1 (numatyta 1) |
| `?radio=0` | be radijo |

Kodas: `web/tv.css`, `web/tv.js` (+ `vendor/hls.light.min.js`), surenkama `tools/build.py`.

## Build
```bash
python3 tools/build.py        # → index.html
```
Pakeitus `web/src.html`, visada perbuildink ir commitink `index.html`.

## Duomenys
Puslapis kas 20 s kreipiasi į `alerts.json` šalia savęs. Nėra failo → rodoma „offline“, visos šalys pilkos. Mygtukas **Demo** perjungia demonstracinius scenarijus.

Formatas, raktai `LTU LVA EST FIN POL UKR` (UKR turi papildomą `regions: {"UA-63":"red"}`):
```json
{"LTU":{"level":"red|yellow|white|none","kind":"air|weather|chem|other","text":"…","time":"ISO8601","url":"…"}}
```

Šaltiniai: [docs/SOURCES.md](docs/SOURCES.md). Architektūra ir planas: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Statusas
- [x] Žemėlapis (Canvas + SVG), eskizo stilius, kortelės, detalių langas, Demo
- [x] Surinkėjas `collector/` + GitHub Actions (ciklas kas 90 s, duomenys šakoje `data`)
- [x] Sritys: LT apskritys, LV savivaldybės, EE maakond, FI maakunta, PL vaivadijos, UA sritys
- [x] Sluoksniai: Visi / ✈ Kariniai / ☂ Orai
- [x] Garsas ir naršyklės pranešimas, kai pakyla oro pavojus (🔕 → 🔔 LT → 🔔 visos)
- [x] Neveikiantis ar neegzistuojantis oro pavojaus šaltinis → „Oro pavojaus būsena nenustatyta“ (ne „saugu“)
- [x] Pasenę duomenys (>20 min) – įspėjimas, (>30 min) – žemėlapis ir kortelės išblukinami
- [ ] Ukraina: oficialus API raktas (laukiama), dalinis pavojus
- [ ] Lietuva: veikiantis oro pavojaus šaltinis (lt72.lt blokuoja GitHub, 403)
- [ ] Latvija, Suomija: viešo mašininio oro pavojaus šaltinio nėra
- [ ] Android APK (cell broadcast / 112 programėlių pranešimai)

Svarbu: tai nėra oficiali perspėjimo sistema ir negali jos pakeisti. Visada vadovaukitės oficialiais pranešimais (cell broadcast, sirenos, LRT / ERR / LSM / Yle).
