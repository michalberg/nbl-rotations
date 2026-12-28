<?php
// Cron na hostingu ho volá každých 15 minut, v časech zápasů spustí workflow Scrape & Generate
// na GitHubu. Nahrazuje nespolehlivé plánované spouštění GitHubu.
// Token leží mimo veřejnou složku, stačí mu právo Actions (read and write) k tomuto repozitáři.
declare(strict_types=1);

const API = 'https://api.github.com/repos/michalberg/nbl-rotations/actions/workflows/scrape.yml';
const TOKEN = __DIR__ . '/../../nbl-github-token.txt';
const STAV = __DIR__ . '/nbl-spust-stav.json';
const ADRESY_CRONU = ['62.109.128.59', '62.109.150.10', '62.109.128.13'];
const ODSTUP = 600; // když workflow běželo před méně než 10 minutami, nespouští se znovu

// Září až červen: 19–21 h každou čtvrthodinu, v 18, 21, 22 a 23 h jednou
function jeCas(DateTime $ted): bool
{
    $hodina = (int) $ted->format('G');
    if (in_array((int) $ted->format('n'), [7, 8], true) || $hodina < 18) {
        return false;
    }
    return in_array($hodina, [19, 20], true) || (int) $ted->format('i') < 15;
}

function github(string $metoda, string $cesta, string $token, string $telo = ''): array
{
    $c = curl_init(API . $cesta);
    curl_setopt_array($c, [
        CURLOPT_CUSTOMREQUEST => $metoda,
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_TIMEOUT => 20,
        CURLOPT_USERAGENT => 'nbldata.cz',
        CURLOPT_HTTPHEADER => ['Accept: application/vnd.github+json', 'Authorization: Bearer ' . $token],
    ]);
    if ($telo !== '') {
        curl_setopt($c, CURLOPT_POSTFIELDS, $telo);
    }
    $odpoved = curl_exec($c);
    $kod = curl_getinfo($c, CURLINFO_HTTP_CODE);
    if ($odpoved === false || $kod < 200 || $kod >= 300) {
        throw new RuntimeException("GitHub: HTTP $kod " . curl_error($c));
    }
    return json_decode($odpoved, true) ?: [];
}

function spust(): string
{
    $token = is_readable(TOKEN) ? trim((string) file_get_contents(TOKEN)) : '';
    if ($token === '') {
        throw new RuntimeException('Chybí soubor s tokenem');
    }
    $behy = github('GET', '/runs?per_page=1', $token)['workflow_runs'] ?? [];
    if ($behy && time() - strtotime($behy[0]['created_at']) < ODSTUP) {
        return 'vynecháno, workflow běželo před chvílí';
    }
    github('POST', '/dispatches', $token, '{"ref":"master"}');
    return 'spuštěno';
}

header('Content-Type: application/json; charset=utf-8');
$stav = is_file(STAV) ? (json_decode((string) file_get_contents(STAV), true) ?: []) : [];

// Ostatní návštěvníci vidí jen výsledek posledního pokusu; HEAD posílá Webglobe při založení úlohy
date_default_timezone_set('Europe/Prague');
if ($_SERVER['REQUEST_METHOD'] === 'GET' && in_array($_SERVER['REMOTE_ADDR'], ADRESY_CRONU, true)
    && jeCas(new DateTime())) {
    try {
        $stav = ['cas' => date('c'), 'ok' => true, 'vysledek' => spust()];
    } catch (Throwable $e) {
        $stav = ['cas' => date('c'), 'ok' => false, 'vysledek' => $e->getMessage()];
    }
    file_put_contents(STAV, json_encode($stav, JSON_UNESCAPED_UNICODE), LOCK_EX);
}
echo json_encode($stav ?: ['vysledek' => 'zatím nespuštěno'], JSON_UNESCAPED_UNICODE);
