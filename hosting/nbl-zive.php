<?php
// Průběh jednoho zápasu z FIBA LiveStats pro vrstvu statistik přes přenos: ?z=ID.
// Zdroj má půl megabajtu a nedovolí čtení z cizích stránek, proto ho hosting zeštíhlí a sdílí všem divákům.
// Ke každému stažení si pamatuje, co ukazovaly hodiny, podle toho se vrstva zpozdí za obrazem.
declare(strict_types=1);

const SLOZKA = __DIR__ . '/nbl-zive-cache';
const PLATNOST = 4;             // sekund mezi dotazy na zdroj, ať se dívá kdokoli
const PLATNOST_KONEC = 86400;
const SITUACE = ['fromturnover' => 'z', '2ndchance' => 'd', 'fastbreak' => 'r', 'pointsinthepaint' => 'v'];
// Zpoždění obrazu: počítače, které čtou čas z přenosu, posílají naměřené sekundy, ostatním se vrací prostřední hodnota
const ZP_PLATI = 300;           // sekund, po kterých se měření zapomene
const ZP_MEZE = [0, 180];       // co je mimo, je pozastavené video nebo chyba
const ZP_OBVYKLE = [20, 80];    // jedno nebo dvě měření se berou, jen když leží tady
const ZP_NEJVIC = 300;          // tolik měření se u zápasu nejvýš drží
const HISTORIE = 20 * 60;       // tolik sekund hodin zpět dostane prohlížeč

function zdroj(string $id): string
{
    // NBL_ZIVE_ZDROJ slouží jen k místnímu zkoušení
    return (getenv('NBL_ZIVE_ZDROJ') ?: 'https://fibalivestats.dcd.shared.geniussports.com/data') . "/$id/data.json";
}

function stahni(string $id): ?array
{
    $c = curl_init(zdroj($id));
    curl_setopt_array($c, [
        CURLOPT_RETURNTRANSFER => true, CURLOPT_FOLLOWLOCATION => true, CURLOPT_MAXREDIRS => 3,
        CURLOPT_TIMEOUT => 8, CURLOPT_ENCODING => '', CURLOPT_USERAGENT => 'nbldata.cz',
    ]);
    $t = curl_exec($c);
    $d = curl_getinfo($c, CURLINFO_HTTP_CODE) === 200 ? json_decode((string) $t, true) : null;
    return isset($d['tm']['1'], $d['tm']['2']) ? $d : null;
}

function sekundy(string $h): int
{
    $c = array_map('intval', explode(':', $h));
    return ($c[0] ?? 0) * 60 + ($c[1] ?? 0);
}

/** Čtvrtina jako jedno číslo, prodloužení pokračují pětkou */
function ctvrtina(array $e): int
{
    return (int) $e['period'] + (($e['periodType'] ?? '') === 'OVERTIME' ? 4 : 0);
}

/** Celé jméno osoby z týmu nebo ze stolku, prázdné, když ho zdroj nemá */
function jmeno($o): string
{
    return is_array($o) ? trim(preg_replace('/\s+/u', ' ', ($o['firstName'] ?? '') . ' ' . ($o['familyName'] ?? ''))) : '';
}

function zestihli(array $d): array
{
    $tymy = [];
    foreach (['1', '2'] as $t) {
        $hraci = [];
        foreach ($d['tm'][$t]['pl'] ?? [] as $n => $p) {
            $hraci[$n] = [$p['scoreboardName'] ?? $p['name'] ?? '', (string) ($p['shirtNumber'] ?? ''), (int) ($p['starter'] ?? 0),
                           trim(($p['firstName'] ?? '') . ' ' . ($p['familyName'] ?? ''))];
        }
        $tymy[] = ['n' => trim(preg_replace('/\s+/u', ' ', $d['tm'][$t]['name'])), 'k' => $d['tm'][$t]['code'] ?? '', 'h' => (object) $hraci,
                   'tr' => jmeno($d['tm'][$t]['coachDetails'] ?? null),
                   'as' => array_values(array_filter(array_map(static fn($n) => jmeno($d['tm'][$t]["assistcoach{$n}Details"] ?? null), [1, 2, 3])))];
    }
    // [čtvrtina, zbývá sekund, tým, hráč, akce, druh, úspěch, skóre domácích, hostů, situace], od začátku zápasu
    // situace: z ze ztráty soupeře, d druhá šance, r protiútok, v vymezené území
    $akce = [];
    foreach (array_reverse($d['pbp'] ?? []) as $e) {
        $akce[] = [ctvrtina($e), sekundy($e['gt']), (int) $e['tno'], (int) $e['pno'], $e['actionType'], $e['subType'] ?? '',
                   (int) $e['success'], (int) $e['s1'], (int) $e['s2'],
                   implode('', array_intersect_key(SITUACE, array_flip($e['qualifier'] ?? [])))];
    }
    $posledni = $d["pbp"][0] ?? null;
    $stolek = $d['officials'] ?? [];
    return ['tymy' => $tymy, 'akce' => $akce,
            'rozhodci' => array_values(array_filter(array_map(static fn($n) => jmeno($stolek["referee$n"] ?? null), [1, 2, 3]))),
            'komisar' => jmeno($stolek['commissioner'] ?? null), 'divaci' => (int) ($d['attendance'] ?? 0),
            'konec' => $posledni && $posledni['actionType'] === 'game' && $posledni['subType'] === 'end',
            'ted' => [ctvrtina(['period' => $d['period'] ?? 0, 'periodType' => $d['periodType'] ?? '']), sekundy((string) ($d['clock'] ?? '0:0'))]];
}

/** Společné zpoždění z čerstvých měření [čas, sekundy], null, když se na ně nedá spolehnout */
function zpozdeni(array $mereni): ?float
{
    $s = array_column(array_filter($mereni, static fn($m) => $m[0] > time() - ZP_PLATI), 1);
    sort($s);
    $n = count($s);
    if (!$n) {
        return null;
    }
    $m = ($s[intdiv($n - 1, 2)] + $s[intdiv($n, 2)]) / 2;
    return $n > 2 || ($m >= ZP_OBVYKLE[0] && $m <= ZP_OBVYKLE[1]) ? round($m, 1) : null;
}

date_default_timezone_set('Europe/Prague');
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Cache-Control: no-store');
$id = (string) ($_GET['z'] ?? '');
if (!preg_match('/^\d{5,9}$/D', $id)) {
    http_response_code(400);
    exit('{"chyba":"Chybí číslo zápasu"}');
}
// Jen zápasy z rozpisu letošní ligy, ať skript neslouží cizím a neplní disk
$rozpis = is_file(__DIR__ . '/nbl-rozpis-cache.json') ? json_decode((string) file_get_contents(__DIR__ . '/nbl-rozpis-cache.json'), true) : null;
if ($rozpis && !in_array($id, array_column($rozpis['zapasy'], 'game_id'), true)) {
    http_response_code(404);
    exit('{"chyba":"Zápas není v rozpisu"}');
}
is_dir(SLOZKA) || mkdir(SLOZKA);
$soubor = SLOZKA . "/$id.json";
$cti = static fn(): array => (is_file($soubor) ? json_decode((string) file_get_contents($soubor), true) : null) ?: ['pokus' => 0, 'hodiny' => []];
$stare = static fn(array $z): bool => microtime(true) - $z['pokus'] >= (($z['data']['konec'] ?? false) ? PLATNOST_KONEC : PLATNOST);
$z = $cti();
// Zdroje se ptá jen jeden dotaz a drží přitom zámek. Ostatní na něj nečekají a hned dostanou poslední známý stav,
// jen když ještě žádný není, počkají na první stažení.
if ($stare($z)) {
    $zamek = fopen(SLOZKA . "/$id.zamek", 'c');
    if (flock($zamek, $z['pokus'] ? LOCK_EX | LOCK_NB : LOCK_EX)) {
        $z = $cti();
        if ($stare($z)) {
            $d = stahni($id);
            $z['pokus'] = $t = round(microtime(true), 1);
            if ($d) {
                $z['data'] = zestihli($d);
                [$p, $s] = $z['data']['ted'];
                $n = count($z['hodiny']);
                // když hodiny stojí, stačí první a poslední okamžik
                if ($n > 1 && array_slice($z['hodiny'][$n - 1], 1) === [$p, $s] && array_slice($z['hodiny'][$n - 2], 1) === [$p, $s]) {
                    array_pop($z['hodiny']);
                }
                $z['hodiny'][] = [$t, $p, $s];
            }
            // přejmenování vymění soubor naráz, nikdo tak nepřečte rozepsaný
            if (file_put_contents("$soubor.novy", json_encode($z, JSON_UNESCAPED_UNICODE)) !== false) {
                rename("$soubor.novy", $soubor);
            }
        }
        flock($zamek, LOCK_UN);
    }
}
if (empty($z['data'])) {
    http_response_code(404);
    exit('{"chyba":"Zápas zatím nemá data"}');
}
// Kolik lidí se dívá: počet dotazů v každé minutě živého zápasu, nic o návštěvnících. Jeden divák se ptá asi 12krát za minutu.
if (!$z['data']['konec'] && ($p = fopen(SLOZKA . "/$id-divaci.json", 'c+')) && flock($p, LOCK_EX)) {
    $pocty = json_decode((string) stream_get_contents($p), true) ?: [];
    $minuta = date('Y-m-d H:i');
    $pocty[$minuta] = ($pocty[$minuta] ?? 0) + 1;
    rewind($p);
    ftruncate($p, 0);
    fwrite($p, json_encode($pocty));
    fclose($p);
}
// Měření zpoždění: k je náhodná značka otevřené stránky, ať má každý počítač jen jeden, poslední údaj
$zpozdeni = null;
if (!$z['data']['konec']) {
    $soubor = SLOZKA . "/$id-zpozdeni.json";
    $nacti = static fn(): array => (is_file($soubor) ? json_decode((string) file_get_contents($soubor), true) : null) ?: [];
    $mereni = $nacti();
    $k = (string) ($_GET['k'] ?? '');
    $zp = (string) ($_GET['zp'] ?? '');
    if (preg_match('/^[a-z0-9]{6,12}$/D', $k) && preg_match('/^\d{1,4}(\.\d)?$/D', $zp)
        && ($zamek = fopen(SLOZKA . "/$id-zpozdeni.zamek", 'c')) && flock($zamek, LOCK_EX)) {
        $uloz = static fn(string $kam, array $co) => file_put_contents("$kam.novy", json_encode($co)) !== false && rename("$kam.novy", $kam);
        $mereni = array_filter($nacti(), static fn($m) => $m[0] > time() - ZP_PLATI);
        $vmezich = $zp >= ZP_MEZE[0] && $zp <= ZP_MEZE[1];
        if ($vmezich && (isset($mereni["_$k"]) || count($mereni) < ZP_NEJVIC)) {
            $mereni["_$k"] = [time(), (float) $zp];
            $uloz($soubor, $mereni);
        }
        // Záznam pro pozdější vyhodnocení, za každou minutu: počet počítačů, výsledek, nejmenší, největší a poslední hodnota mimo meze
        $prubeh = SLOZKA . "/$id-zpozdeni-prubeh.json";
        $radky = (is_file($prubeh) ? json_decode((string) file_get_contents($prubeh), true) : null) ?: [];
        $minuta = date('Y-m-d H:i');
        $s = array_column($mereni, 1) ?: [null];
        $radky[$minuta] = [count($mereni), zpozdeni($mereni), min($s), max($s), $vmezich ? $radky[$minuta][4] ?? null : (float) $zp];
        $uloz($prubeh, $radky);
        flock($zamek, LOCK_UN);
    }
    $zpozdeni = zpozdeni($mereni);
}
$od = microtime(true) - HISTORIE;
ob_start('ob_gzhandler');
echo json_encode(['cas' => round(microtime(true), 1), 'zpozdeni' => $zpozdeni,
    'hodiny' => array_values(array_filter($z['hodiny'], static fn($h) => $h[0] >= $od))]
    + $z['data'], JSON_UNESCAPED_UNICODE);
