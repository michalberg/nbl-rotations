// Switch "compare with the previous season": shared state, controls and diff badges.
// State is remembered in localStorage and written to the URL (?srovnani=celek|datum).
const SeasonCompare = (() => {
    const STORE = 'nblSrovnani';
    const PARAM = 'srovnani';
    const MIN_GP = 5;  // fewer games in either season = grey badge
    const LOWER_IS_BETTER = new Set(['tovPerGame', 'pfPerGame', 'drtg', 'tov', 'pf',
        'opp_ptsPerGame', 'opp_fgPct', 'opp_fg3Pct', 'opp_ftPct', 'opp_rebPerGame',
        'opp_orebPerGame', 'opp_astPerGame', 'opp_stlPerGame', 'opp_blkPerGame']);
    const NEUTRAL = new Set(['pace', 'minPerGame', 'usagePct']);
    const ATTEMPTS = {fgPct: 'fga', fg2Pct: 'fg2a', fg3Pct: 'fg3a', ftPct: 'fta',
        tsPct: 'fga', efgPct: 'fga',
        opp_fgPct: 'opp_fga', opp_fg3Pct: 'opp_fg3a', opp_ftPct: 'opp_fta'};

    const state = {on: false, mode: 'celek', sort: 'hodnota'};
    try { Object.assign(state, JSON.parse(localStorage.getItem(STORE)) || {}); } catch (e) { /* private mode */ }
    const urlMode = new URLSearchParams(location.search).get(PARAM);
    if (urlMode === 'celek' || urlMode === 'datum') { state.on = true; state.mode = urlMode; }

    let cfg = null;

    function save() {
        try { localStorage.setItem(STORE, JSON.stringify(state)); } catch (e) { /* private mode */ }
        syncUrl();
    }
    function syncUrl() {
        const url = new URL(location.href);
        if (state.on) url.searchParams.set(PARAM, state.mode); else url.searchParams.delete(PARAM);
        try { history.replaceState(null, '', url); } catch (e) { /* file:// */ }
    }

    function fmtDate(d) {
        const [y, m, day] = d.split('-');
        return `${+day}.\u00a0${+m}.\u00a0${y}`;
    }

    function renderControls() {
        const btn = (attr, val, label, active, tip) =>
            `<button class="tf-btn${active ? ' active' : ''}" data-${attr}="${val}"${tip ? ` data-cmp-tip="${tip}"` : ''}>${label}</button>`;
        let html = `<button class="cmp-switch" role="switch" aria-checked="${state.on && cfg.hasData}"${cfg.hasData ? '' : ' disabled'}>` +
            `<span class="cmp-knob"></span>${cfg.hasData ? `Srovnat s\u00a0${cfg.season}` : `Bez dat ze\u00a0sezony ${cfg.season}`}</button>`;
        if (active()) {
            const override = cfg.override ? cfg.override() : '';
            html += `<span class="cmp-group"><span class="tf-label">proti:</span>` + (override
                ? `<span class="cmp-override">${override}</span>`
                : btn('mode', 'celek', 'celé sezoně', state.mode === 'celek') +
                  btn('mode', 'datum', 'stejnému datu', state.mode === 'datum', `Zápasy do ${fmtDate(cfg.cutoff)}`)) + '</span>';
            if (cfg.sortable) {
                html += `<span class="cmp-group"><span class="tf-label">řadit podle:</span>` +
                    btn('sort', 'hodnota', 'hodnoty', state.sort === 'hodnota') +
                    btn('sort', 'zmena', 'změny', state.sort === 'zmena') + '</span>';
            }
            if (cfg.note) html += `<span class="cmp-note">${cfg.note()}</span>`;
        }
        cfg.mount.innerHTML = html;
        cfg.mount.querySelector('.cmp-switch').addEventListener('click', () => { state.on = !state.on; changed(); });
        for (const key of ['mode', 'sort']) {
            cfg.mount.querySelectorAll(`[data-${key}]`).forEach(b =>
                b.addEventListener('click', () => { state[key] = b.dataset[key]; changed(); }));
        }
    }

    function changed() { save(); renderControls(); cfg.onChange(); }

    function active() { return !!cfg && cfg.hasData && state.on; }

    function num(v) {
        if (typeof v === 'number') return v;
        if (typeof v !== 'string' || !v.trim()) return null;
        if (v.includes(':')) { const [m, s] = v.split(':').map(Number); return m * 60 + s; }
        const n = parseFloat(v);
        return isNaN(n) ? null : n;
    }

    // Change of a stat between two stats objects, or null when it cannot be compared
    function change(key, cur, prev) {
        if (!cur || !prev) return null;
        const a = num(cur[key]), b = num(prev[key]);
        if (a === null || b === null) return null;
        const att = ATTEMPTS[key];
        if (att && (cur[att] === 0 || prev[att] === 0)) return null;
        return {diff: a - b, small: cur.gp < MIN_GP || prev.gp < MIN_GP};
    }

    function badge(key, cur, prev) {
        const c = change(key, cur, prev);
        if (!c) return '';
        const isTime = typeof prev[key] === 'string' && prev[key].includes(':');
        const abs = Math.abs(c.diff);
        const text = isTime ? `${Math.floor(abs / 60)}:${String(Math.round(abs % 60)).padStart(2, '0')}`
                            : abs.toFixed(key === 'per' ? 2 : 1);
        const zero = !/[1-9]/.test(text);
        const good = LOWER_IS_BETTER.has(key) ? c.diff < 0 : c.diff > 0;
        const cls = zero || c.small || NEUTRAL.has(key) ? 'cmp-neutral' : good ? 'positive' : 'negative';
        const prevText = isTime ? prev[key] : num(prev[key]).toFixed(key === 'per' ? 2 : 1) + (/Pct$/.test(key) ? '\u00a0%' : '');
        const tip = `${cfg.season}: ${prevText} · zápasy: ${prev.gp}${c.small ? ' · malý vzorek' : ''}`;
        return `<span class="cmp-badge ${cls}" data-cmp-tip="${tip}">${zero ? '' : c.diff > 0 ? '+' : '\u2212'}${text}</span>`;
    }

    // Append badges to a rendered table; its header cells carry the stat keys
    function decorate(table, rows, keys, getPrev, nameNote) {
        if (!active()) return;
        const cols = [...table.querySelectorAll('thead th')].map(th => th.dataset.key);
        table.querySelectorAll('tbody tr').forEach((tr, i) => {
            const cur = rows[i], prev = getPrev(cur);
            cols.forEach((key, c) => {
                if (keys.has(key)) tr.cells[c].insertAdjacentHTML('beforeend', badge(key, cur, prev));
            });
            const note = nameNote(cur);
            if (note) tr.cells[1].insertAdjacentHTML('beforeend', `<span class="cmp-badge cmp-neutral cmp-name">${note}</span>`);
        });
    }

    // Comparator by change: solid samples first, then small samples, then no data
    function compareByChange(key, desc, getPrev) {
        const rank = c => !c ? 2 : c.small ? 1 : 0;
        return (x, y) => {
            const a = change(key, x, getPrev(x)), b = change(key, y, getPrev(y));
            if (rank(a) !== rank(b)) return rank(a) - rank(b);
            return a ? (desc ? b.diff - a.diff : a.diff - b.diff) : 0;
        };
    }

    // One floating tooltip for all badges, also ones rendered later
    const tip = document.createElement('div');
    tip.className = 'cmp-tooltip';
    document.addEventListener('mouseover', e => {
        const el = e.target.closest?.('[data-cmp-tip]');
        if (!el) { tip.style.display = 'none'; return; }
        if (!tip.parentNode) document.body.appendChild(tip);
        tip.textContent = el.dataset.cmpTip;
        tip.style.display = 'block';
        const r = el.getBoundingClientRect();
        tip.style.left = Math.max(4, Math.min(r.left, innerWidth - tip.offsetWidth - 8)) + 'px';
        tip.style.top = (r.top - tip.offsetHeight - 6 < 0 ? r.bottom + 6 : r.top - tip.offsetHeight - 6) + 'px';
    });

    return {
        state, active, badge, decorate, compareByChange,
        // cfg: mount, season, cutoff, hasData, onChange, [sortable], [override()], [note()]
        init(config) { cfg = config; if (state.on && cfg.hasData) syncUrl(); renderControls(); },
        refresh() { if (cfg) renderControls(); },
        show(visible) { if (cfg) cfg.mount.classList.toggle('hidden', !visible); },
        sortByChange: () => active() && state.sort === 'zmena',
        // For pages that always compare: remember the baseline without switching badges on
        setMode(mode) { state.mode = mode; try { localStorage.setItem(STORE, JSON.stringify(state)); } catch (e) { /* private mode */ } },
        yearBefore: d => (+d.slice(0, 4) - 1) + d.slice(4),
    };
})();
