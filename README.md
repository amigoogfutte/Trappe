# Trappeopmåling

App til opmåling og tegning af trapper. Trapperne gemmes i Home Assistant.

- Lige trapper, kvartsvingstrapper (med repos eller svingtrin) og U-trapper (2 løb + halvrepos, 3 løb + 2 kvartrepos, eller med svingtrin)
- Billeder af hver trappetype at vælge ud fra
- Forskudte (balancerede) svingtrin: alle trin har samme grund målt på ganglinjen (B/2 fra ydersiden), med minimumsbredde i den smalle ende
- Regner antal stigninger, stigning, grund, trappeformel, hældning og fri højde ud
- Tegner snit (udfoldet langs ganglinjen for svingede trapper) og plan med mål
- **DXF** til AutoCAD (1 enhed = 1 mm, lag: TRIN, VANGE, DAEK, HUL, MAAL, TEKST, GANGLINJE)
- **PDF**-tegneark i A4 liggende med snit, plan og titelfelt, klar til print
- **Komponenter**: stykliste og målsatte emnetegninger af trin, svingtrin, repospladers, stødtrin (valgfrit) og vanger (ens dele samles med antal) – også med i PDF og DXF
- **Vanger** beregnes langs hver sides kant gennem trinforkanterne – buede gennem sving (med ordinater til skabelon), øverste vange afskåret i overkant dæk, noter til trin og stødtrin optrukket; tegnes altid som venstre og højre (spejlvendt); nederste vanger flugter med overkant repos, vægvanger på øvre løb står på reposen
- **Hak til stolper** i trin, svingtrin, reposplader og afkortning af stødtrin findes automatisk og målsættes
- **Stolper**: hjørnestolper ved frie sider (inder-/yderside) og valgfrie endestolper i bund og/eller top – fra underste gulv (topstolper fra 10 cm under dækket) til over gelænderhøjde, midt i vangen med målsatte udfræsninger på emnetegningen
- **3D-oversigt** af den færdige trappe, som kan drejes, flyttes og zoomes, med auto-præsentation og fuld skærm – også som oversigtsside i PDF
- **Delplaner 1:1** som PDF: hel størrelse (plotter) eller opdelt på A4/A3 til at tape sammen, med 100 mm kontrolmål – evt. kun udvalgte positioner
- ⚙️ **Del programmet** på e-mail (computer) eller e-mail og SMS (telefon og tablet)
- Data gemmes under `/config/trappe/trapper/` (én JSON-fil pr. trappe)

## Installation

1. HACS → ⋮ → **Brugerdefinerede repositories** → `https://github.com/amigoogfutte/Trappe`, type **Integration**
2. Installér **Trappeopmåling**, og genstart Home Assistant
3. **Indstillinger → Enheder og tjenester → Tilføj integration → Trappeopmåling**

## Brug

- **Computer:** Vælg **Trapper** i Home Assistants sidemenu.
- **iPhone:** Åbn `https://<din-home-assistant>/trappe-start` i Safari, og vælg **Del → Føj til hjemmeskærm**.
