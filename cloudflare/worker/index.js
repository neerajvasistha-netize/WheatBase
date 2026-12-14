/**
 * WheatBase API. Everything under /api/ is answered here from D1; every other path is the static site.
 * D1 holds a copy derived from web/seed_*.json, so the API never invents data: it is rebuilt on each push.
 *
 *   GET /api/stats                                  record, paper, trait and source counts
 *   GET /api/record/<id>                            one record, with every assembly position
 *   GET /api/search?q=&trait=&chr=&cls=&limit=       full-text search over names, markers, notes, evidence
 *   GET /api/interval?chr=2B&from=30&to=40&asm=      records in a physical interval (RefSeq v2.1 by default)
 *   GET /api/trait/<trait>?limit=                    records for one trait
 *   GET /api/source/<key>                            one study and its records
 *   GET /api/csv?...                                 the same filters, as CSV
 */
const J = (data, status = 200, extra = {}) =>
  new Response(JSON.stringify(data), {
    status,
    headers: { "content-type": "application/json; charset=utf-8",
               "access-control-allow-origin": "*",
               "cache-control": "public, max-age=300", ...extra },
  });
const clamp = (v, d, max) => Math.min(Math.max(parseInt(v ?? d, 10) || d, 1), max);
const COLS = `id,name,cls,trait,chr,start_mb,end_mb,peak_mb,ref,source,grade,marker,pve,stat,effect,donor,country,note,evidence,
              v21_chr,v21_start,v21_end,v21_peak,v21_flag,v1_chr,v1_start,v1_end,v1_peak,v1_flag`;

async function handle(url, env) {
  const p = url.pathname.replace(/^\/api\/?/, "").replace(/\/$/, "");
  const q = url.searchParams;

  if (p === "" || p === "stats") {
    const rows = await env.DB.batch([
      env.DB.prepare("SELECT COUNT(*) n FROM reports"),
      env.DB.prepare("SELECT COUNT(*) n FROM reports WHERE v21_peak IS NOT NULL OR v21_start IS NOT NULL"),
      env.DB.prepare("SELECT COUNT(DISTINCT trait) n FROM reports"),
      env.DB.prepare("SELECT COUNT(*) n FROM sources"),
      env.DB.prepare("SELECT COUNT(*) n FROM papers"),
      env.DB.prepare("SELECT v FROM meta WHERE k='built'"),
    ]);
    return J({ records: rows[0].results[0].n, placed: rows[1].results[0].n, traits: rows[2].results[0].n,
               studies: rows[3].results[0].n, papers: rows[4].results[0].n,
               built: rows[5].results[0]?.v ?? null });
  }

  if (p.startsWith("record/")) {
    const id = decodeURIComponent(p.slice(7));
    const r = await env.DB.prepare(`SELECT ${COLS},asm FROM reports WHERE id=?`).bind(id).first();
    if (!r) return J({ error: "no such record", id }, 404);
    r.asm = r.asm ? JSON.parse(r.asm) : {};
    const src = await env.DB.prepare("SELECT * FROM sources WHERE key=?").bind(r.source).first();
    return J({ record: r, source: src ?? null });
  }

  if (p === "search") {
    const term = (q.get("q") || "").trim();
    const limit = clamp(q.get("limit"), 50, 500);
    if (!term) return J({ error: "q is required" }, 400);
    const filters = [], binds = [term.replace(/["']/g, " ")];
    for (const [k, col] of [["trait", "r.trait"], ["chr", "r.chr"], ["cls", "r.cls"], ["source", "r.source"]])
      if (q.get(k)) { filters.push(`${col}=?`); binds.push(q.get(k)); }
    binds.push(limit);
    const sql = `SELECT ${COLS.split(",").map(c => "r." + c.trim()).join(",")}, bm25(reports_fts) AS score
                 FROM reports_fts JOIN reports r ON r.id = reports_fts.id
                 WHERE reports_fts MATCH ? ${filters.length ? "AND " + filters.join(" AND ") : ""}
                 ORDER BY score LIMIT ?`;
    const { results } = await env.DB.prepare(sql).bind(...binds).all();
    return J({ query: term, count: results.length, limit, records: results });
  }

  if (p === "interval") {
    const chr = q.get("chr"), from = parseFloat(q.get("from")), to = parseFloat(q.get("to"));
    if (!chr || !isFinite(from) || !isFinite(to)) return J({ error: "chr, from and to are required" }, 400);
    const v1 = (q.get("asm") || "").startsWith("RefSeq v1");
    const [c, s, e, pk] = v1 ? ["v1_chr", "v1_start", "v1_end", "v1_peak"] : ["v21_chr", "v21_start", "v21_end", "v21_peak"];
    const limit = clamp(q.get("limit"), 200, 2000);
    const { results } = await env.DB.prepare(
      `SELECT ${COLS} FROM reports WHERE ${c}=?
         AND ( (${pk} IS NOT NULL AND ${pk} BETWEEN ? AND ?)
            OR (${s} IS NOT NULL AND ${e} IS NOT NULL AND ${s} <= ? AND ${e} >= ?) )
       ORDER BY COALESCE(${pk},${s}) LIMIT ?`)
      .bind(chr, from, to, to, from, limit).all();
    return J({ chr, from, to, assembly: v1 ? "RefSeq v1.0" : "RefSeq v2.1", count: results.length, records: results });
  }

  if (p.startsWith("trait/")) {
    const trait = decodeURIComponent(p.slice(6)), limit = clamp(q.get("limit"), 200, 2000);
    const { results } = await env.DB.prepare(
      `SELECT ${COLS} FROM reports WHERE trait=? ORDER BY chr, COALESCE(v21_peak,v21_start) LIMIT ?`)
      .bind(trait, limit).all();
    return J({ trait, count: results.length, records: results });
  }

  if (p.startsWith("source/")) {
    const key = decodeURIComponent(p.slice(7));
    const src = await env.DB.prepare("SELECT * FROM sources WHERE key=?").bind(key).first();
    if (!src) return J({ error: "no such study", key }, 404);
    const { results } = await env.DB.prepare(
      `SELECT ${COLS} FROM reports WHERE source=? ORDER BY chr, COALESCE(v21_peak,v21_start) LIMIT 2000`).bind(key).all();
    return J({ source: src, count: results.length, records: results });
  }

  if (p === "csv") {
    const where = [], binds = [];
    for (const [k, col] of [["trait", "trait"], ["chr", "chr"], ["cls", "cls"], ["source", "source"], ["grade", "grade"]])
      if (q.get(k)) { where.push(`${col}=?`); binds.push(q.get(k)); }
    const limit = clamp(q.get("limit"), 5000, 20000); binds.push(limit);
    const { results } = await env.DB.prepare(
      `SELECT ${COLS} FROM reports ${where.length ? "WHERE " + where.join(" AND ") : ""}
       ORDER BY chr, COALESCE(v21_peak,v21_start) LIMIT ?`).bind(...binds).all();
    const cols = COLS.split(",").map(c => c.trim());
    const esc = v => v == null ? "" : /[",\n]/.test(String(v)) ? `"${String(v).replace(/"/g, '""')}"` : String(v);
    const body = [cols.join(","), ...results.map(r => cols.map(c => esc(r[c])).join(","))].join("\n");
    return new Response(body, { headers: { "content-type": "text/csv; charset=utf-8",
      "content-disposition": 'attachment; filename="WheatBase_selection.csv"', "access-control-allow-origin": "*" } });
  }

  return J({ error: "unknown endpoint", see: ["/api/stats", "/api/record/<id>", "/api/search?q=",
             "/api/interval?chr=&from=&to=", "/api/trait/<trait>", "/api/source/<key>", "/api/csv"] }, 404);
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (!url.pathname.startsWith("/api")) return env.ASSETS.fetch(request);
    if (request.method === "OPTIONS")
      return new Response(null, { headers: { "access-control-allow-origin": "*",
        "access-control-allow-methods": "GET,OPTIONS", "access-control-max-age": "86400" } });
    if (request.method !== "GET") return J({ error: "GET only" }, 405);
    try { return await handle(url, env); }
    catch (e) { return J({ error: "query failed", detail: String(e).slice(0, 300) }, 500); }
  },
};
