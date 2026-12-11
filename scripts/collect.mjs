// Refresh the verified fallback snapshot for the three example tokens.
// Uses the public CoinGecko onchain (GeckoTerminal) API, or the CoinGecko Pro
// onchain API when COINGECKO_API_KEY is set in the environment / .env.
import { writeFileSync, readFileSync, existsSync } from "node:fs";

let key = process.env.COINGECKO_API_KEY || "";
if (!key && existsSync(".env")) {
  const m = readFileSync(".env", "utf8").match(/^COINGECKO_API_KEY=(.+)$/m);
  if (m) key = m[1].trim();
}
const base = key
  ? "https://pro-api.coingecko.com/api/v3/onchain"
  : "https://api.geckoterminal.com/api/v2";
const headers = { accept: "application/json", ...(key ? { "x-cg-pro-api-key": key } : {}) };

const EXAMPLES = [
  "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263", // BONK
  "EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm", // dogwifhat
  "ETUaxqMBuFhewfvMZpycKBg5N4fAD24iqyYUzVkjpump", // brand-new launchpad token
];

const sleep = ms => new Promise(r => setTimeout(r, ms));
async function getJson(url) {
  for (let i = 0; i < 5; i++) {
    const r = await fetch(url, { headers });
    if (r.ok) return r.json();
    await sleep(4000 * (i + 1));
  }
  throw new Error("API did not answer: " + url);
}
const tokens = {};
for (const addr of EXAMPLES) {
  const tok = await getJson(`${base}/networks/solana/tokens/${addr}`);
  const pools = await getJson(`${base}/networks/solana/tokens/${addr}/pools?page=1`);
  tokens[addr] = { token: tok.data.attributes, pools: pools.data };
  console.log(addr, tok.data.attributes.symbol, "pools:", pools.data.length);
}
writeFileSync("snapshot.json", JSON.stringify({ taken_at: new Date().toISOString(), source: "CoinGecko onchain API", tokens }, null, 1));
console.log("wrote snapshot.json");
