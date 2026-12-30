# NBL Rotations - nbldata.cz

Vizualizace rotací hráčů a statistická analýza české basketbalové ligy (NBL). Automaticky stahuje rozpis a výsledky z [nbl.basketball](https://nbl.basketball), parsuje play-by-play data z FIBA LiveStats API a generuje interaktivní grafy a statistiky. Vzorem mi byl web [www.nbarotations.info](https://nbarotations.info/). Názory a návrhy na vylepšení napište na opavak@gmail.com

## Co to umí

### Detail zápasu
- **Rotační grafy** – po minutách zobrazují, kdo byl na hřišti, s barevným kódováním
- **Box score** z PBP dat (body, doskoky, asistence, bloky, ztráty, …)
- **+/−** pro každého hráče i po minutách
- **Průběh skóre** – vizualizace vývoje skóre v čase, s vyznačeným clutch time
- **Herní situace** – body ze ztrát, z vymezeného území (paint), z druhých šancí, z rychlých protiútoků, z lavičky, největší vedení, nejdelší scoring run

### Statistiky hráčů
- Sezónní průměry a celkové hodnoty, na stránce hráče i percentil v lize
- Leaderboard (TOP hráči v každé kategorii)
- **Forma** – trend výkonnosti v čase
- **Dvojice** – nejčastější přihrávkové dvojice (passer → scorer)
- **Nejlepší výkony** – sezónní rekordy hráče v každé statistice

### Statistiky týmů
- Sezónní průměry (základní, střelba, fauly a ztráty, soupeř, doubles, pokročilé)
- **Herní situace** – agregované situační statistiky napříč sezónou
- **Dvojice** – heatmapa a tabulka přihrávkových dvojic v týmu
- Pokročilé metriky: Pace, ORTG, DRTG, Net Rating

### Clutch time
- Posledních 5 minut 4. čtvrtiny a celé prodloužení, dokud je rozdíl skóre do 5 bodů (zápasy, kde to trvalo aspoň 30 sekund)
- Skupina statistik u hráčů a týmů, vyrovnané koncovky na stránce týmu, úsek v grafu zápasu

### TOP stránky
- **TOP zápasy** – rekordy zápasů (skóre, rozdíl, fauly, trojky, …)
- **TOP výkony** – ligové TOP 5 v každé kategorii + přehled triple doubles
- **Milníky** – hráči blízko kariérních milníků, před zápasem i jubilejní zápasy a výhry trenérů a zápasy rozhodčích
- **Ratings** – on/off statistiky a lineup analýza

### Srovnání sezón
- Každá sezóna má vlastní statistiky, zápasy různých sezón se nesčítají
- Přepínač srovnání s minulou sezónou ve statistikách týmů a hráčů a na stránkách hráčů
- **Srovnání** – největší změny hráčů a týmů proti minulé sezóně

## Použití

```bash
# Aktivace virtualenv
source .venv/bin/activate

# Vyhledání nově dohraných zápasů, zápis do games.json
python main.py --scrape

# Totéž + vygenerování stránek a statistik
python main.py --scrape --generate

# Přegenerování všeho z games.json
python main.py --all
python main.py --archive 2017 2024      # doplní starší sezóny do games.json, pak spustit --all

# Jeden konkrétní zápas podle FIBA LiveStats ID
python main.py --game-id 2803564
```

## Automatická aktualizace

Web aktualizuje GitHub Actions (`.github/workflows/scrape.yml`). V sezóně běží každý den mezi 18:00 a 24:00, mezi 19:00 a 21:00 každých 15 minut. Spouští ho cron na českém hostingu přes skript `hosting/nbl-spust.php`, protože plánované spouštění na GitHubu je nespolehlivé; to zůstává jako záloha. Skript potřebuje token GitHubu s právem Actions (read and write) k tomuto repozitáři, uložený na hostingu mimo veřejnou složku v souboru `nbl-github-token.txt`. Když přibudou zápasy, uloží je do repozitáře a GitHub Pages web nasadí. Běh jde spustit i ručně v záložce Actions.

## Rozpis zápasů

U zápasů, které v rozpisu ještě nemají skóre, se konec zápasu pozná z dat FIBA LiveStats. Poslední rozpis se ukládá do `schedule.json` a použije se, když hosting neodpovídá. Když je starší než 4 dny, běh skončí chybou.

Zápasy z rozpisu dostanou stránku asi dva týdny předem (srovnání soupeřů, forma, vzájemné zápasy), po odehrání ji na stejné adrese nahradí stránka zápasu. Přenos a záznam na TVCOM bere web z rozpisu ligy (`tvcom` v `schedule.json`), přehrávač se načte až po klepnutí.

Přenos se statistikami (`prenos/`) kreslí přes přehrávač TVCOM vrstvu se statistikami. Sám ukazuje karty k událostem (koše, trestné hody, bloky, zisky, fauly od třetího, šňůry, období bez bodu, time-outy a kolik jich týmu zbývá, double-double, milníky), všechny vlevo dole. Srovnání týmů a hráče na hřišti si zapíná divák. Co se v zápase děje, počítá `js/deje.js`. Budoucí a právě hraný zápas má přenos, živé statistiky i srovnání před zápasem na jedné stránce `game/ID.html`, `prenos/?z=ID&tv=GUID` slouží záznamům. Průběh zápasu bere ze skriptu `hosting/nbl-zive.php`, který zeštíhlí data FIBA LiveStats. S `&skore=1` vrací jen skóre a čas, podle nich hlavní stránka ukazuje stav hraných zápasů. Zdroj vydává data v dávkách po 30 sekundách, skript si pro další přijde, jakmile dávka vyprší, a hodiny váže k času zápisu (`Last-Modified`). U živého zápasu zároveň počítá dotazy po minutách do `nbl-zive-cache/ID-divaci.json` na hostingu, bez údajů o návštěvnících; dvanáct dotazů za minutu odpovídá zhruba jednomu divákovi. Dotazy se zapnutými statistikami v obraze počítá zvlášť v `ID-cteni.json`, za každou minutu tři čísla: grafika není vidět, je vidět bez potvrzeného času, čas se čte. Přehrávač svou pozici nesděluje, proto si stránka po zapnutí statistik v obraze čte čas a skóre z grafiky přenosu (`js/obraz.js`, zná grafiku TVCOM a České televize). Umí to jen prohlížeče postavené na Chromiu (Chrome, Edge, Brave) na počítači a divák musí povolit sdílení karty. Živě pak statistiky jedou přímo podle přečteného času. Bez toho se do obrazu nic nekreslí, u živého zápasu běží statistiky aspoň pod videem s odhadnutým zpožděním. Odhad zpřesňují počítače, které čas z obrazu čtou: s dotazem na data pošlou naměřené zpoždění a náhodnou značku otevřené stránky, hosting z posledních pěti minut vrátí všem prostřední hodnotu (`nbl-zive-cache/ID-zpozdeni.json`). Platí až od tří měřících počítačů, protože jednotlivá měření se liší i o minutu. Do té doby, a na začátku každého zápasu, je to 40 s. Průběh po minutách zůstává v `nbl-zive-cache/ID-zpozdeni-prubeh.json`. Karty doplňují sezónní čísla hráčů a nejdelší šňůru týmu, počítá je `web/milestones.py` ke dni zápasu. Místní náhled: `ZIVE=$PWD/hosting/nbl-zive.php php -S 127.0.0.1:8014 -t docs hosting/mistni-nahled.php`.

Halu, diváky, rozhodčí a trenéry zápasů drží `data/details.json`, stránky sekce Liga tvoří `web/league.py`. Trenéry má FIBA LiveStats, ostatní web ligy. U nových zápasů je doplní aktualizace přes `hosting/nbl-rozpis.php?zapas=…`, celé znovu je načte `python main.py --details` (jen z českého počítače). `data/history.json` obsahuje nominace rozhodčích od roku 1998 a návštěvnost před rokem 2017.

Vzájemné bilance na stránkách před zápasem počítají výsledky od sezóny 1998/99. Ty před sezónou 2017/18 jsou v `data/old_results.json` z archivu na nbl.basketball a už se nemění (znovu je stáhne `python main.py --old-results`). Které dřívější názvy patří dnešním klubům, určuje `STARE` v `web/previews.py`.

Milníky hráčů (`web/milestones.py`, `js/milniky.js`) sčítají celou kariéru v lize. Sezóny před rokem 2017 a zápasy, které LiveStats nemá celé, doplňuje `data/careers.json` z profilů na nbl.basketball. Soubor se obnovuje ručně příkazem `python main.py --careers`, hlavně když do ligy přijdou noví hráči.

Starší sezóny pocházejí z archivu na nbl.basketball a sahají do 2017/18, dřívější zápasy odkaz na FIBA LiveStats nemají. Baráž se do statistik ligy nepočítá. V letech 2017/18 a 2018/19 chybí v datech druh útoku (rychlý protiútok, druhá šance, vymezené území). Web nese jen data stránek (`docs/data/web`), mezivýsledky zůstávají v `build/` a souhrn letošní a minulé sezóny pro srovnání v `data/`.

Záznam FIBA LiveStats se někdy přeruší před koncem zápasu. Takový zápas má na své stránce upozornění a správný konečný výsledek, ale ze sezónních statistik se počítá jen do výher a proher. Prvních 14 dnů se při každém běhu kontroluje, jestli FIBA data doplnila, a pak se zápas přepočítá.

## Struktura

```
nbl_rotations/
  scraper.py      # rozpis zápasů a hledání nově dohraných
  fetcher.py      # stahování dat z FIBA LiveStats API + cache
  parser.py       # parsování PBP do datových struktur (vč. qualifiers)
  rotations.py    # výpočet rotací (stinty hráčů)
  ratings.py      # ORTG/DRTG metriky
  clutch.py       # clutch time
  lineups.py      # pětice a on/off statistiky
  stats.py        # sezónní log, agregace statistik
  compare.py      # srovnání s minulou sezónou
  generator.py    # generování HTML + JSON pro vizualizaci
hosting/          # PHP skripty na českém hostingu: rozpis z nbl.basketball a spouštění aktualizace
templates/        # Jinja2 šablony mezivýsledků (build/, necommituje se)
nbl_rotations/web/  # sestavení webu z dat a mezivýsledků
static/web/       # CSS a skripty webu
static/karty/     # písmo a podklady obrázků pro sdílení
docs/             # vygenerovaný statický web (GitHub Pages)
games.json        # databáze dohraných zápasů
schedule.json     # poslední stažený rozpis
```

## Závislosti

```
pip install -r requirements.txt
```

- `requests` – HTTP klient
- `jinja2` – šablony
