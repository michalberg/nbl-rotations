<?php
// Rozpis zápasů z nbl.basketball jako JSON. Web NBL odmítá požadavky ze serverů GitHubu,
// proto ho stahuje český hosting. Adresa je pevná a web se stahuje nejvýš jednou za 6 hodin.
declare(strict_types=1);

const ZDROJ = 'https://nbl.basketball/zapasy?d_od=&d_do=&k=0';
const CACHE = __DIR__ . '/nbl-rozpis-cache.json';
const PLATNOST = 6 * 3600;
const PAUZA_PO_CHYBE = 900;

function stahni(): string
{
    $c = curl_init(ZDROJ);
    curl_setopt_array($c, [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_TIMEOUT => 20,
        CURLOPT_USERAGENT => 'nbldata.cz',
    ]);
    $html = curl_exec($c);
    $kod = curl_getinfo($c, CURLINFO_HTTP_CODE);
    if ($html === false || $kod !== 200) {
        throw new RuntimeException("nbl.basketball: HTTP $kod " . curl_error($c));
    }
    return $html;
}

function text(DOMNode $n): string
{
    return trim(preg_replace('/\s+/u', ' ', $n->textContent));
}

function rozeber(string $html): array
{
    $dom = new DOMDocument();
    @$dom->loadHTML('<?xml encoding="utf-8"?>' . $html);
    $x = new DOMXPath($dom);
    $zapasy = [];
    foreach ($x->query('//tbody/tr') as $tr) {
        $datum = $x->query('./td[@data-sort]/@data-sort', $tr)->item(0);
        $odkaz = $x->query('.//a[contains(@href, "fibalivestats.com")]/@href', $tr)->item(0);
        $tymy = $x->query('./td/div[contains(@class, "d-flex")]/div[count(div) = 2][1]/div', $tr);
        if (!$datum || !$odkaz || $tymy->length < 2
            || !preg_match('/^(\d{4}-\d\d-\d\d)-(\d\d)-(\d\d)$/', $datum->nodeValue, $d)
            || !preg_match('~/(\d+)/?$~', $odkaz->nodeValue, $id)) {
            continue;
        }
        $z = [
            'game_id' => $id[1], 'date' => $d[1], 'time' => "$d[2]:$d[3]",
            'team1' => text($tymy->item(0)), 'team2' => text($tymy->item(1)),
        ];
        // Skóre jen u dohraných zápasů, ty mají odkaz „review“
        $review = $x->query('.//a[normalize-space() = "review"]', $tr)->length > 0;
        $skore = $x->query('.//a[contains(@href, "#tab-pane-one")]', $tr)->item(0);
        if ($review && $skore && preg_match('/^(\d+) (\d+)$/', text($skore), $s)) {
            $z['score1'] = (int) $s[1];
            $z['score2'] = (int) $s[2];
        }
        // Přenos nebo záznam na TVCOM, u budoucích zápasů asi týden dopředu
        $tv = $x->query('.//a[contains(@href, "embed.tvcom.cz")]/@href', $tr)->item(0);
        if ($tv && preg_match('~embed\.tvcom\.cz/([0-9a-f-]{36})~i', $tv->nodeValue, $t)) {
            $z['tvcom'] = strtolower($t[1]);
        }
        $zapasy[] = $z;
    }
    if (!$zapasy) {
        throw new RuntimeException('V rozpisu nejsou žádné zápasy, web se asi změnil');
    }
    return $zapasy;
}

header('Content-Type: application/json; charset=utf-8');
$cache = is_file(CACHE) ? json_decode((string) file_get_contents(CACHE), true) : null;
$ted = time();

if (!$cache || $ted >= $cache['dalsi_pokus']) {
    try {
        $cache = ['stazeno' => $ted, 'dalsi_pokus' => $ted + PLATNOST, 'chyba' => null,
                  'zapasy' => rozeber(stahni())];
    } catch (Throwable $e) {
        // Při chybě slouží dál starý rozpis; stáří hlídá skript na GitHubu podle „stazeno“
        $cache = ['stazeno' => $cache['stazeno'] ?? 0, 'dalsi_pokus' => $ted + PAUZA_PO_CHYBE,
                  'chyba' => $e->getMessage(), 'zapasy' => $cache['zapasy'] ?? []];
    }
    file_put_contents(CACHE, json_encode($cache, JSON_UNESCAPED_UNICODE), LOCK_EX);
}
echo json_encode($cache, JSON_UNESCAPED_UNICODE);
