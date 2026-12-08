---
name: cro-udkast
description: Byg et visuelt CRO-udkast af en kundes landingsside i kundens eget udseende, med Udkast / Live i dag, Desktop / Mobil og noter med begrundelser. Brug ved "lav et CRO-udkast", "CRO af <url>", "gør siden bedre til at konvertere", "landingsside-udkast til <kunde>".
---

# CRO-udkast

Du bygger ét CRO-udkast af én side (eller to) for én kunde. Målet er flere henvendelser eller salg fra de besøgende, der allerede kommer. Ikke et nyt design for designets skyld: behold det, siden allerede gør godt.

Spørg kun om det, du ikke selv kan finde: kundens navn og den side, udkastet gælder. Alt andet finder du selv på siden og skriver dine antagelser i `notes.md`.

## Hårde regler

1. **Intet opdigtet bevis.** Hvert tal, anmeldelse, citat, certifikat, garanti, kundenavn, pris og løfte på siden kommer fra kundens egen side, kundens egne oplysninger eller data, kunden har givet dig. Citater ordret. Manglende tillid er en markeret plads ("skal bekræftes", "plads til anmeldelser"), aldrig opfundet. Aldrig et branchetal præsenteret som kundens eget.
2. **Ingen AI-billeder** af kunden, deres folk eller deres arbejde, medmindre kunden har sagt ja skriftligt. Mangler et billede: en tom, mærket plads, "Jeres eget billede her" (se `skabelon/build.py`, `slot()`).
3. **Data fra kundens egne systemer** (login, booking- eller adminsystem, tal fra mails og møder) står ikke på siden, før kunden har sagt ja. Brug det til at finde hullerne, og tilbyd det i en note: "Jeres system viser X: vil I vise det?". Læg det i `src/backend/`.
4. **Ingen pop-ups.** Et budskab hører hjemme i et banner eller på selve siden.
5. **Kundens eget udseende**, aldrig dit eget: deres farver, skrift, logo, billeder og tone. Læs farver og skrift af den rigtige side, gæt ikke.

## Trin 1: mappe

Opret `kunder/<kunde-slug>/` med `src/`, `src/backend/` og `img/`. Er mappen der allerede, så læs `notes.md` og fortsæt derfra.

## Trin 2: hent det rigtige materiale

```
python3 tools/live.py <url> kunder/<slug> --navn <side>
```

Det gemmer skærmbilleder af siden i dag (1280 og 390 bredt, animationer frosset, cookiebanner væk) som `img/live_<side>_desktop.jpg` / `_mobile.jpg`, sidens synlige tekst som `src/<side>.txt`, og sidens farver og skrifttyper som `src/look.json`.

Læs også kundens andre sider (forside, om, priser, kontakt, referencer) og gem teksten i `src/`. Det, du skriver på udkastet, som ikke står på de sider, går i `src/facts.md` med kilde.

Hent kundens egne billeder (logo, fotos, folk, arbejde) fra deres side til `img/`, komprimeret (lang side højst 1600 px, webp eller jpg). Færre, ægte billeder slår en fyldt side.

Har kunden Google Ads, så spørg efter søgeordene og annoncerne til siden: siden skal svare på det, annoncen lover.

## Trin 3: Fase 0 i notes.md, før noget HTML

Læs `metode/metode.md` og skriv derefter i `notes.md`, med dine egne ord om netop denne kunde, under præcis disse overskrifter:

```
## Besøgende   (én typisk besøgende, lige efter klikket, og deres praktiske og følelsesmæssige tilstand)
## Bekymringer (hver konkret grund til at tøve, som liste: råmaterialet til hele siden)
## Rejsen      (trinene fra "landet" til "tog kontakt", og hvad de skal bruge ved hvert trin)
## Sektioner   (tabel: hver sektion -> den bekymring den svarer på eller det trin den flytter. Svarer den på ingen, ryger den)
## Annoncematch (søgninger og annoncelofter -> hvor siden svarer på dem)
## Bevis brugt (hver påstand -> kilde. Ubekræftet = "skal bekræftes")
## Kilder      (hver side og fil, med dato)
```

## Trin 4: byg

Kopiér `skabelon/skabelon.html` til `kunder/<slug>/<slug>_template.html` og `skabelon/build.py` til mappen. Udfyld:

- **Viserens top:** kundens navn, sidens navn, dato, "ikke en officiel side", accentfarve fra kunden. Linjen "Det ændrer vi" (højst 6 korte punkter), adressen i browserrammen.
- **Selve udkastet** (inde i `<template id="docPage">`) i kundens look. Det skal ligne deres side på en god dag: hero, billeder, knapper. Ikke et notat med kort.
- **Noter** (`<div class="cro-note">`) under de sektioner, du har ændret: hvad og hvorfor, med tal fra deres side. Noterne er slået fra, når siden åbner.
- Billeder som `%%IMG:navn%%` (filen `img/navn.webp|jpg|png|svg`), skærmbilleder som `%%LIVE:<side>_desktop%%`.

Følg `metode/tjekliste.md` (tekst, mobil, formular, knapper). Byg:

```
python3 kunder/<slug>/build.py
```

Det skriver `kunder/<slug>/<slug>_udkast.html`, én fil med alle billeder indbygget, højst 16 MB.

## Trin 5: tjek dit eget arbejde

1. `python3 tools/qa.py kunder/<slug>/<slug>_udkast.html` skal ende uden FEJL. Ret og kør igen.
2. Tag skærmbilleder af hver tilstand (Udkast/Live, Desktop/Mobil, Noter til/fra) og se på dem. Ret det, der ser forkert ud: afskåret tekst, brudte billeder, vandret scroll, en sektion der ligner en stump. At bestå QA er gulvet, ikke målet.
3. Læs teksten som en dansk læser: stavefejl, blandet sprog, afkortede etiketter.
4. Sammenlign hvert tal og navn på udkastet med `src/`. Fjern det, du ikke kan finde kilde til, og skriv resten under "Bevis brugt".
5. Konverteringsrunden i `metode/tjekliste.md`, del C: gå siden igennem som den besøgende, klik hvert trin, send en tom formular, og ret hver fejl.

## Trin 6: afslut

Skriv `kunder/<slug>/opsummering.md`: hvad der ændres (højst 5 linjer pr. side), hvad kunden skal bekræfte, og hvad du besluttede uden at spørge. Slut med linjen:

`CRO-udkast bygget: kunder/<slug>/<slug>_udkast.html`

Filen kan åbnes direkte i en browser og sendes som den er, eller lægges op som en privat side (fx en Claude-artefakt), så kunden får et link.
