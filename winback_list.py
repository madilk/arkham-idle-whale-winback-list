"""
Win-back list of idle high-balance wallets via the Arkham API.

Source: verbatim from the blog post
https://www.scalolabs.com/blog/web3-analytics/find-the-whale-who-ghosted-you-building-a-win-back-list-from-idle-on-chain-balances-arkham-api
(the "everything stitched into one script" block).

Changes vs the post (nothing else is altered):
  1. API_KEY is read from the ARKHAM_API_KEY environment variable
     (falls back to the post's "YOUR_API_KEY" placeholder).
  2. The "\n" inside the final print(f"...") was restored; the blog page
     rendering had collapsed it into a literal line break.

Requires: pip install requests
"""

import os
import requests
from datetime import datetime, timezone

API_KEY = os.environ.get("ARKHAM_API_KEY", "YOUR_API_KEY")
HEADERS = {"API-Key": API_KEY}
PRODUCT_ENTITY = "hyperliquid"  # swap for your own product's entity id
BALANCE_MIN = 50000
IDLE_DAYS_MIN = 60

# Step 1: pull who moved value with your product over a long window
resp = requests.get(
    f"https://api.arkm.com/counterparties/entity/{PRODUCT_ENTITY}",
    params={"timeLast": "180d", "limit": 200},
    headers=HEADERS,
)
resp.raise_for_status()
long_window = resp.json()

wallets = []
for chain, rows in long_window.items():
    for row in rows:
        addr_info = row["address"]
        if not addr_info.get("contract") and not addr_info.get("depositServiceID"):
            wallets.append(addr_info["address"])

print(f"Found {len(wallets)} candidate wallets")

# Step 2 and 3: value each wallet, then check when they last touched you
candidates = []

for address in wallets:
    bal_resp = requests.get(
        f"https://api.arkm.com/balances/address/{address}",
        headers=HEADERS,
    )
    if bal_resp.status_code != 200:
        continue

    total_held = sum(bal_resp.json()["totalBalance"].values())
    if total_held < BALANCE_MIN:
        continue

    transfer_resp = requests.get(
        "https://api.arkm.com/transfers/unenriched",
        params={"base": PRODUCT_ENTITY, "counterparties": address, "limit": 1},
        headers=HEADERS,
    )
    if transfer_resp.status_code != 200:
        continue

    transfers = transfer_resp.json().get("transfers", [])
    if not transfers:
        continue

    last_transfer = transfers[0]
    last_seen = last_transfer["blockTimestamp"]
    days_idle = (
        datetime.now(timezone.utc)
        - datetime.fromisoformat(last_seen.replace("Z", "+00:00"))
    ).days

    was_withdrawal = last_transfer["fromAddress"]["address"].lower() == address.lower()

    if days_idle >= IDLE_DAYS_MIN and was_withdrawal:
        candidates.append({
            "address": address,
            "held": total_held,
            "days_idle": days_idle,
            "last_seen": last_seen,
        })

# Step 4: print the win-back list, biggest and stalest first
candidates.sort(key=lambda c: c["held"] * c["days_idle"], reverse=True)

print(f"\n{'Address':44} {'Held (USD)':>15} {'Idle Days':>10}")
print("-" * 75)
for c in candidates:
    print(f"{c['address']:44} {c['held']:>15,.2f} {c['days_idle']:>10}")
