# ExitCheck — Can you sell it back?

**Before you buy, check the exit door.** Paste any Solana token address and ExitCheck
answers, in plain language, the question every newcomer actually has: *if I buy this,
can I sell it back?* One traffic light (green / amber / red), the reasons in human
words, and what selling $10, $100 or $1,000 would really return from the pool today.
No wallet connect, no jargon, works on a phone.

- **Live demo:** https://cyclone-crypto.github.io/exitcheck/
- **Demo video:** `docs/exitcheck-demo.mp4` (also on YouTube — link in the submission)

![Home](docs/screenshots/1-home.png)
![BONK — green](docs/screenshots/2-bonk-green.png)
![Brand-new token — red](docs/screenshots/3-new-token-red.png)
![Mobile](docs/screenshots/4-mobile.png)

## How it works

1. Paste a Solana token address (or tap a real example: BONK, dogwifhat, or a
   brand-new launchpad token).
2. ExitCheck reads the token and its pools from CoinGecko onchain data, and checks
   the token mint itself on Solana mainnet.
3. You get a 0–100 exit score with plain-language reasons: how much money is really
   in the pools, how old the oldest pool is, whether trading is real or frenzied,
   sell pressure in the deepest pool, and whether mint/freeze authority can still
   hurt you.
4. The sell simulator estimates what $10 / $100 / $1,000 sells would return from the
   deepest pool (constant-product approximation, labelled as an estimate).
5. Copy a share text or download a share card to warn a friend before they ape.

If the live API is rate-limited, the three example tokens fall back to a verified
snapshot (`snapshot.json`, refreshed by `npm run collect`) and the page says so.

## How CoinGecko API is used

CoinGecko onchain data is the product's engine. For any pasted address the app calls:

- `GET /networks/solana/tokens/{address}` — name, symbol, price, FDV, total reserve,
  24h volume.
- `GET /networks/solana/tokens/{address}/pools` — every pool's reserve, creation
  time, and 24h buy/sell transactions.

From those, ExitCheck computes total liquidity, oldest-pool age, volume-to-liquidity
ratio, sell pressure, the exit score, and the sell simulator. The public
GeckoTerminal API is used by default so the demo needs no key; set
`COINGECKO_API_KEY` in `.env` and `npm run collect` uses the CoinGecko Pro onchain
API (`pro-api.coingecko.com/api/v3/onchain`, `x-cg-pro-api-key` header) instead.
CoinGecko attribution is shown in the footer wherever data is displayed.

## How Solana is used

Everything is Solana: token and pool data is Solana onchain data (network id
`solana`), and the app additionally talks to Solana mainnet RPC directly —
`getAccountInfo` on the pasted mint to parse mint authority and freeze authority
from the SPL mint account, and `getSlot` for a live mainnet liveness line in the
footer. No wallet connection or signing is required, by design: a pre-buy check
should cost the user nothing and risk nothing.

## Run it

```bash
npm start          # http://localhost:8080 (static, zero dependencies)
npm run collect    # refresh snapshot.json from CoinGecko onchain API
```

Optional: copy `.env.example` to `.env` and add your CoinGecko Analyst key for the
collector. Never commit a real key. The app itself is a single static page
(`index.html`) and deploys anywhere, including GitHub Pages.

## Honest limits

- The sell simulator is a constant-product estimate from the deepest pool's
  reserves, not a routed quote; concentrated-liquidity pools can differ.
- A green light means the exit exists *today*. Liquidity can be pulled and prices
  can fall; ExitCheck checks the door, not the future. Not financial advice.
