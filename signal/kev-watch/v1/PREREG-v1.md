# 🔮 KEV-WATCH · dopředný test · PŘEDREGISTRACE v1

🔴 ZMRAZENO D193 · 2026-09-26 · PŘED prvním zápisem do knihy.
Tento soubor se NEMĚNÍ. Změna pravidla = nová verze (v2), stará kniha zůstává.
Otisk tohoto souboru se zapisuje do genesis záznamu knihy.

## Otázka
Když Cyber Signal zmíní CVE, které v tu chvíli NENÍ v CISA KEV, a titulek položky
nese slovník zneužití, dostane se to CVE do KEV výrazně častěji než CVE bez něj?

## Původ (a proč je to jen hypotéza)
Explorativní nález D193 nad 13. 7.–27. 8.: 6 z 11 označených vs 1 z 200 neoznačených
později v KEV. Regex byl laděn pohledem na tytéž případy → možné přeučení.
Proto platí JEN to, co tato kniha naměří DOPŘEDU.

## Pravidlo v1 (přesně, beze změn během testu)
Označeno = titulek položky odpovídá regexu (bez ohledu na velikost písmen):
```
\b(exploit(ed|ing|ation|ations)?\b(?! chain| code)|in the wild|in attacks|under attack|leveraged in|actively|zero-day)
```
Zdroj „CISA KEV" se vylučuje (už v KEV je). CVE se zapisuje jednou — při první zmínce.
CVE, které je v KEV už v okamžiku zápisu, se zapíše jako `kev_at_flag` a z testu se vyřazuje
(slouží jen pro metriku „po faktu").

## Kohorty
- **seed-D193**: CVE zmíněná 27. 8.–26. 9., která k okamžiku zápisu (26. 9.) NEJSOU v KEV.
  Pečeť = 26. 9.; výsledek je budoucí vůči pečeti. Hlásí se ZVLÁŠŤ.
- **daily**: od 27. 9. každý den po vydání Signálu.

## Primární metrika
Pro každé rameno: podíl CVE, která vstoupí do KEV **do 60 dní od zápisu** (pečeti).
Poměr = podíl(označené) / podíl(neoznačené).

## Rozhodnutí
Rozhoduje se, až bude **≥ 20 označených CVE vyřešených** (vstup do KEV, nebo 60 dní bez něj),
nejpozději **31. 12. 2026** s tím, co bude.
- **PROŠLO**: poměr ≥ 5 A podíl(označené) ≥ 20 %
- **ZABITO**: poměr < 2 NEBO podíl(označené) < 10 % → pravidlo v1 je mrtvé a řekne se to nahlas
- mezi tím: nerozhodnuto, pokračuje se do 31. 12.

## Sekundární (neslouží k rozhodnutí)
- **Předstih**: dny od zápisu do vstupu do KEV (medián, rozpětí).
- **Proti inkumbentovi**: EPSS k datu zápisu. Přidává označení informaci NAD EPSS?
  Poměr počítán zvlášť jen pro CVE s EPSS < 0,1 v den zápisu.
- **Skóre Signálu** u označených, které vstoupily (podhodnocuje je severity?).

## Co tento test NEŘÍKÁ
- nic o CVE, která Signál nezmínil
- KEV je americký seznam; „nevstoupilo do KEV" ≠ „nebylo zneužito"
- regex čte titulky anglických médií; jiné jazyky a zdroje mimo feed nevidí
