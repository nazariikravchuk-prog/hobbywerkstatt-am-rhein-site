// Anonymous click counter: no cookies, no IP or user data stored – only monthly sums per event type and page.
const TYPES = new Set(["wa", "tel", "book", "calc_use", "calc_wa", "route", "review", "book_send", "mail", "wa_menu"]);
export async function onRequestPost({ request, env }) {
  try {
    if (!env.EV) return new Response(null, { status: 204 });
    const ua = request.headers.get("user-agent") || "";
    if (/bot|crawl|spider|slurp|lighthouse|headless/i.test(ua)) return new Response(null, { status: 204 });
    const d = await request.json().catch(() => ({}));
    const t = String(d.t || "");
    if (!TYPES.has(t)) return new Response(null, { status: 204 });
    const p = String(d.p || "/").replace(/[^a-z0-9\/._-]/gi, "").slice(0, 90) || "/";
    const month = new Date().toISOString().slice(0, 7);
    const keys = [`hw:m:${month}|${t}|${p}`, `hw:t:${month}|${t}`];
    await Promise.all(keys.map(async k => {
      const v = parseInt((await env.EV.get(k)) || "0", 10);
      await env.EV.put(k, String(v + 1), { expirationTtl: 60 * 60 * 24 * 800 });
    }));
  } catch (e) {}
  return new Response(null, { status: 204 });
}
export const onRequestGet = () => new Response(null, { status: 405 });
