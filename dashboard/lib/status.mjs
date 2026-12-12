import {timingSafeEqual, createHash} from 'node:crypto';

export const REPOSITORIES = {bist: 'Mertsaglm/bist-analiz', gold: 'Mertsaglm/gold_tracking_system'};
export function authorized(header, password) {
  if (!password || !header?.startsWith('Basic ')) return false;
  let given;
  try { given = Buffer.from(header.slice(6), 'base64').toString('utf8'); } catch { return false; }
  const hash = s => createHash('sha256').update(s).digest();
  return timingSafeEqual(hash(given), hash(`mert:${password}`));
}

export function validate(data, market) {
  const obj = x => x && typeof x === 'object' && !Array.isArray(x);
  const num = x => typeof x === 'number' && Number.isFinite(x);
  const nullable = x => x === null || num(x);
  const account = a => obj(a) && ['cash_try','contributed_try','realized_try'].every(k=>num(a[k]))
    && ['equity_try','pnl_try'].every(k=>nullable(a[k])) && Array.isArray(a.positions) && Array.isArray(a.fills)
    && a.positions.every(p=>obj(p) && typeof p.symbol==='string' && typeof p.quantity==='string' && num(p.cost_try)
      && nullable(p.value_try) && nullable(p.pnl_try))
    && a.fills.every(f=>obj(f) && typeof f.symbol==='string' && ['BUY','SELL'].includes(f.side)
      && num(f.price) && num(f.notional_cents) && num(f.fee_cents));
  if (!data || data.schema_version !== 2 || data.market !== market || data.mode !== 'paper'
    || !Array.isArray(data.decisions) || !account(data.strategy) || !account(data.benchmark)
    || !Number.isFinite(Date.parse(data.generated_at)) || !Number.isFinite(Date.parse(data.analysis_date))
    || !obj(data.health) || !Array.isArray(data.health.errors) || !data.health.errors.every(x=>typeof x==='string')
    || !num(data.health.quote_coverage) || !num(data.health.expected_quotes)
    || !obj(data.quotes) || !Array.isArray(data.history) || !obj(data.budget)
    || !num(data.budget.monthly_try) || !obj(data.feedback) || !obj(data.learning)
    || !obj(data.news) || !Array.isArray(data.news.items) || !Array.isArray(data.news.sources)
    || !obj(data.legacy) || !Array.isArray(data.legacy.sources) || !Array.isArray(data.legacy.recent)
    || !data.decisions.every(d=>obj(d) && typeof d.symbol==='string'
       && ['AL','SAT','TUT','BEKLE','VERİ BEKLENİYOR'].includes(d.action)
       && Array.isArray(d.reasons) && d.reasons.every(x=>typeof x==='string') && nullable(d.price))) {
    throw new Error('Portföy verisinin biçimi doğrulanamadı.');
  }
  const invalid = (data.risk_factors != null && (!obj(data.risk_factors) || !Object.values(data.risk_factors).every(t=>obj(t) && ['gold_direct','gold_related'].includes(t.factor) && typeof t.label==='string')))
    || (data.portfolio_experiments != null && (!obj(data.portfolio_experiments)
      || typeof data.portfolio_experiments.status!=='string'
      || !Array.isArray(data.portfolio_experiments.accounts)
      || !data.portfolio_experiments.accounts.every(c=>obj(c) && typeof c.id==='string' && account(c.strategy)
        && obj(c.strategy.parts) && Array.isArray(c.diagnostics)
        && (c.target_portfolio == null || (obj(c.target_portfolio) && Array.isArray(c.target_portfolio.rows)
          && c.target_portfolio.rows.every(r=>obj(r) && typeof r.symbol==='string'
            && ['core','tactical'].includes(r.book) && nullable(r.target_weight_pct)))))
      || (data.portfolio_experiments.comparison != null && (!obj(data.portfolio_experiments.comparison)
        || !Array.isArray(data.portfolio_experiments.comparison.arms)
        || !data.portfolio_experiments.comparison.arms.every(a=>obj(a) && typeof a.id==='string'
          && nullable(a.wealth_try) && num(a.contributed_try) && nullable(a.twr_pct)
          && nullable(a.max_drawdown_pct))))))
    || (data.risk != null && (!obj(data.risk) || !Array.isArray(data.risk.stress)
      || !data.risk.stress.every(x=>obj(x) && num(x.fall_pct) && nullable(x.loss_try))
      || !Array.isArray(data.risk.missing) || !data.risk.missing.every(x=>typeof x==='string')))
    || (data.candidates != null && (!Array.isArray(data.candidates) || !data.candidates.every(c=>obj(c) && typeof c.name==='string' && account(c.strategy) && account(c.benchmark) && obj(c.evidence))))
    || (data.monitoring != null && (!obj(data.monitoring) || !obj(data.monitoring.calendar)
      || !['years','full_days','half_days'].every(k=>Array.isArray(data.monitoring.calendar[k]))
      || !['entry_window','observation_window'].every(k=>obj(data.monitoring[k]) && ['open','close','half_day_close'].every(t=>/^\d{2}:\d{2}$/.test(data.monitoring[k][t])))))
    || (data.risk_control != null && (!obj(data.risk_control) || !Array.isArray(data.risk_control.reasons)))
    || (data.funnel != null && (!obj(data.funnel) || !obj(data.funnel.groups)
      || !Object.values(data.funnel.groups).every(num) || !num(data.funnel.total)))
    || data.decisions.some(d => (d.change != null && (!obj(d.change) || !Array.isArray(d.change.items)
      || !d.change.items.every(obj))) || (d.checks != null && (!Array.isArray(d.checks)
      || !d.checks.every(c=>obj(c) && typeof c.check==='string'
        && ['geçti','kaldı','değerlendirilmedi'].includes(c.status)))));
  if (invalid) throw new Error('Portföy açıklamalarının biçimi doğrulanamadı.');
  return data;
}

async function readArchive(market, filename, {token, fetcher = fetch} = {}) {
  if (market === 'bist' && !token) throw new Error('Özel BIST deposu için sunucuda GitHub okuma bağlantısı eksik.');
  const headers = {Accept: 'application/vnd.github.raw+json', 'X-GitHub-Api-Version': '2022-11-28'};
  if (token) headers.Authorization = `Bearer ${token}`;
  const url = `https://api.github.com/repos/${REPOSITORIES[market]}/contents/data/advisor/${filename}?ref=main`;
  const response = await fetcher(url, {headers, signal: AbortSignal.timeout(15000), redirect: 'error'});
  if (!response.ok) throw new Error(`Portföy arşivi alınamadı (HTTP ${response.status}).`);
  const reader = response.body.getReader();
  const chunks = []; let size = 0;
  try {
    while (true) {
      const {value, done} = await reader.read(); if (done) break;
      size += value.length;
      if (size > 2_000_000) { await reader.cancel(); throw new Error('Portföy dosyası beklenen sınırı aşıyor.'); }
      chunks.push(value);
    }
  } finally { reader.releaseLock(); }
  return JSON.parse(Buffer.concat(chunks).toString('utf8'));
}

export async function readRemote(market, options) {
  return validate(await readArchive(market, 'latest.json', options), market);
}

export function readRemoteHealth(market, options) {
  return readArchive(market, 'session_health.json', options);
}

function validSessionHealth(data, market) {
  const rows = data?.sessions;
  return data?.schema_version === 1 && data.market === market && Array.isArray(rows)
    && data.expected === 20 && rows.length === data.expected
    && rows.every(row => row && /^\d{4}-\d{2}-\d{2}$/.test(row.day)
      && /^\d{4}-\d{2}-\d{2}$/.test(row.source_day)
      && typeof row.sql_valid === 'boolean' && typeof row.complete === 'boolean'
      && typeof row.receipt === 'string'
      && ['runs','spread_runs','data_runs'].every(key => Number.isSafeInteger(row[key]) && row[key] >= 0))
    && data.complete === rows.filter(row => row.complete).length
    && (data.receipt_period == null || (
      typeof data.receipt_period.start === 'string'
      && data.receipt_period.expected === rows.filter(row => row.receipt_supported === true).length
      && data.receipt_period.complete === rows.filter(row => row.receipt_supported === true && row.complete).length
      && data.legacy_complete === rows.filter(row => row.legacy_complete === true).length));
}

export async function collect(reader, healthReader) {
  const markets = Object.keys(REPOSITORIES);
  const results = await Promise.allSettled(markets.map(async market => {
    const [snapshot, health] = await Promise.all([
      reader(market),
      healthReader ? Promise.resolve().then(() => healthReader(market)).catch(() => null) : null,
    ]);
    const data = validate(snapshot, market);
    return validSessionHealth(health, market) ? {...data, session_health: health} : data;
  }));
  const portfolios = {}, errors = {};
  results.forEach((result, i) => {
    if (result.status === 'fulfilled') portfolios[markets[i]] = validate(result.value, markets[i]);
    else errors[markets[i]] = result.reason?.message?.startsWith('Özel BIST') ? result.reason.message : 'Portföy alınamadı. Bağlantı veya üretilen dosya kontrol edilmeli.';
  });
  return {generated_at: new Date().toISOString(), portfolios, errors};
}
