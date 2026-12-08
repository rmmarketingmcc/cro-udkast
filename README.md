# CRO-udkast-agent

En agent til Claude Code, der bygger et visuelt CRO-udkast af en landingsside: siden genopbygget i kundens eget udseende, med det, der får flere besøgende til at tage kontakt. Kunden kan skifte mellem **Udkast** og **Live i dag**, **Desktop** og **Mobil**, og slå **Noter** til, så de kan se hvad der er ændret og hvorfor.

## Sådan virker den

1. **Diagnose før design.** Agenten starter med den besøgende: hvem lander her, hvad er de bange for, og hvilke trin skal de igennem for at tage kontakt. Hver sektion på udkastet skal svare på én bekymring eller flytte ét trin, ellers ryger den. Se `metode/metode.md`.
2. **Kun ægte materiale.** Tal, anmeldelser, citater og billeder kommer fra kundens egen side. Mangler noget, bliver det en markeret plads, aldrig opfundet. Ingen AI-billeder uden kundens ja.
3. **Kundens eget look.** Farver og skrifter læses af den rigtige side.
4. **Tjek før kunden ser det.** Et QA-script fanger vandret scroll, for små knapper, døde links, stavning uden æøå og meget mere. Til sidst en konverteringsrunde, hvor agenten klikker siden igennem som den besøgende. Se `metode/tjekliste.md`.

## Kom i gang

Kræver [Claude Code](https://claude.com/claude-code) og Python 3.

```
git clone https://github.com/rmmarketingmcc/cro-udkast.git
cd cro-udkast
pip install -r requirements.txt
playwright install chromium
claude
```

Skriv så fx:

> Lav et CRO-udkast af https://kunde.dk/side/ for Kunde ApS

Agenten (`.claude/skills/cro-udkast/SKILL.md`) gør resten: henter siden, skriver Fase 0 i `kunder/<kunde>/notes.md`, bygger udkastet og tjekker det. Resultatet er én HTML-fil med alt indbygget, `kunder/<kunde>/<kunde>_udkast.html`, som kan sendes eller lægges op som en privat side med et link.

## Indhold

| Mappe | Hvad |
|---|---|
| `.claude/skills/cro-udkast/` | Selve agenten: trinene, reglerne |
| `metode/` | Metoden (Fase 0, sektioner) og tjeklisten |
| `skabelon/` | Viseren (Udkast/Live, Desktop/Mobil, Noter) og byggescriptet |
| `tools/live.py` | Henter siden i dag: skærmbilleder, tekst, farver og skrifter |
| `tools/qa.py` | Tjekker det færdige udkast |
| `kunder/` | Dine kunders udkast (holdes ude af git) |

## Gode råd

- Giv agenten søgeordene og annoncerne til siden, hvis kunden har Google Ads. Siden skal svare på det, annoncen lover.
- Lov aldrig kunden en bestemt stigning i procent. Udkastet viser, hvad der ændres og hvorfor.
- Det er en gave fra RM Marketing. Brug den frit, også til dine egne kunder (MIT-licens).
