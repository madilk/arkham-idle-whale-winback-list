# Arkham API Win-Back List: Find Idle High-Balance Wallets That Left Your Product

> **Full write-up:** [Find the Whale Who Ghosted You: Building a Win-Back List From Idle On-Chain Balances (Arkham API)](https://www.scalolabs.com/blog/web3-analytics/find-the-whale-who-ghosted-you-building-a-win-back-list-from-idle-on-chain-balances-arkham-api)

## What this does

A churn dashboard says a user stopped showing up. It cannot tell whether they moved to a competitor or whether their money is still sitting in your product waiting for a reason to trade again. This script uses the [Arkham](https://www.arkm.com/) API to tell those two cases apart.

For a product entity (the post uses `hyperliquid` as a public example), it:

1. Pulls counterparties over a long window (180 days; 30 days finds active users, 180 finds the ones who went quiet) and drops contracts and exchange deposit addresses.
2. Checks each wallet's current total balance and keeps those above a threshold (`BALANCE_MIN`, default 50,000 USD).
3. Looks up the wallet's **last transfer with your product** with no time window, and works out days idle.
4. Keeps wallets whose last move was a **withdrawal** (the wallet was the sender), idle for at least `IDLE_DAYS_MIN` (default 60 days). A wallet whose last action was a deposit is not treated as someone who left.
5. Sorts by balance held × idle days: large accounts that have been quiet longest first.

## Business use case for marketers

Most on-chain products have a few accounts like this sitting in plain sight: parked balances that never show up on a dashboard that only tracks logins or app opens. The ranked output is a targeted win-back list instead of a generic re-engagement email blast.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env     # add your Arkham API key, then export it:
export ARKHAM_API_KEY=your_arkham_api_key_here
python winback_list.py
```

Edit the constants at the top of [`winback_list.py`](winback_list.py): `PRODUCT_ENTITY` (swap for your product's Arkham entity id), `BALANCE_MIN`, `IDLE_DAYS_MIN`.

## Required keys

| Variable | Required | Purpose |
|---|---|---|
| `ARKHAM_API_KEY` | Yes | Arkham API access (`API-Key` header). Never commit a real key. |

The script is the stitched, runnable version from the post. Field names follow the Arkham API responses as shown there; check Arkham's API docs if a field changes.

## Files

| File | Source |
|---|---|
| `winback_list.py` | Verbatim from the post's stitched script. Changes: key read from `ARKHAM_API_KEY`; a collapsed `\n` in the final print restored. |
| `requirements.txt` | `requests` |
| `.env.example` | Placeholder for the API key |

## Author

Built by [Adil Khan](https://www.scalolabs.com) at [Scalo Labs](https://www.scalolabs.com) · [LinkedIn](https://www.linkedin.com/in/madilkhan) · [All write-ups](https://www.scalolabs.com/blog)

Questions or improvements? Open an issue.

## License

MIT. See [LICENSE](LICENSE).
