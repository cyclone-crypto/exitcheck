# Superteam Earn submission — Long Tail: Consumer Apps

Listing: https://superteam.fun/earn/listing/long-tail-consumer-apps-with-coingecko-data/
Deadline: 15 Dec 2026, 23:59 UTC. Submit each field below one by one.
Note: link fields already show an `https://` prefix — paste without it.

## Link to Your Submission
cyclone-crypto.github.io/exitcheck/

## Tweet Link
(leave empty — not required)

## Public GitHub repository
github.com/cyclone-crypto/exitcheck

## Demo video
(YouTube link — Tuan uploads docs/exitcheck-demo.mp4 first, then paste it here without https://)

## Project name and one-line pitch
ExitCheck — paste any Solana token and get a plain-language traffic light: can you actually sell it back, and what would $10/$100/$1,000 really return?

## What role does Coingecko API play in your project?
CoinGecko onchain data is the engine. For any pasted Solana token address, ExitCheck calls GET /networks/solana/tokens/{address} (price, FDV, total reserve, 24h volume) and GET /networks/solana/tokens/{address}/pools (each pool's reserve, creation time, 24h buy/sell counts). From that it computes total liquidity, oldest-pool age, volume-to-liquidity ratio, sell pressure, a 0-100 exit score with plain-language reasons, and a sell simulator for $10/$100/$1,000. It runs keyless on the public GeckoTerminal API, with a verified snapshot fallback for the examples, and the collector supports the CoinGecko Pro onchain API via a local .env key. Attribution is shown in the footer.

## How does your project use Solana?
Everything is Solana onchain data (network id solana): the token, its pools, reserves and DEX flow. The app also talks to Solana mainnet RPC directly — getAccountInfo on the pasted mint to parse mint authority and freeze authority from the SPL mint account, and getSlot for a live mainnet liveness line. No wallet connect or signing: a pre-buy check should cost nothing and risk nothing.

## Team members' X handles
@vectorwaveX

## Any feedback on building with Coingecko API?
The token + pools endpoints made a consumer safety check possible in one page. One wish: a single "token security" summary (mint/freeze authority, holder concentration) on the public onchain API would save every builder from parsing mint accounts over RPC like we did.

## Anything Else?
Demo video is on YouTube. Built for people new to crypto: one traffic light, reasons in plain words, share card to warn a friend. Sell figures are labelled estimates from pool reserves, not quotes; not financial advice.

---

## YouTube upload (Tuan)

Title:
ExitCheck — Can You Sell It Back? | CoinGecko Long Tail Hackathon

Description (no links — account not yet verified for external links):
ExitCheck answers the question every newcomer has before buying a Solana token: can I sell it back? Paste any token address and get a plain-language traffic light, the reasons behind it, and what selling 10, 100 or 1,000 dollars would really return from the pool. Built for the CoinGecko Long Tail Hackathon (Consumer Apps track) with CoinGecko onchain data and live Solana mainnet checks. No wallet connect needed.

Settings: not made for kids, visibility Public, regular video (not Shorts).

## Notes
- No X post required for this track; video goes to YouTube.
- Do not delete the repo, demo or video before winners are announced on 22 Dec 2026.
