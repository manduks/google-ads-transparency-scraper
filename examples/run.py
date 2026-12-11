"""Get a competitor's Google Search ads with the 88apps/google-ads-transparency actor on Apify.

Store page: https://apify.com/88apps/google-ads-transparency

Setup:
    pip install "apify-client>=3"
    export APIFY_TOKEN=your_token   # Apify Console > Settings > API & Integrations

Run:
    python run.py
"""
import os
from decimal import Decimal

from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])

# The 30 most recent text (Search) ads that promote allbirds.com, with headline, description and countries.
# For new ads only, use "mode": "new" and run it on a schedule.
run_input = {
    "advertisers": ["allbirds.com"],
    "format": "text",
    "includeDetails": True,
    "maxAdsPerAdvertiser": 30,
}

# Starts the actor and waits for it to finish. USD 0.002 per ad with details: 30 ads = USD 0.06.
run = client.actor("88apps/google-ads-transparency").call(
    run_input=run_input,
    max_total_charge_usd=Decimal("0.10"),
)
if run is None:
    raise SystemExit("The run did not finish.")
print(f"Run {run.id} finished with status {run.status}")

for ad in client.dataset(run.default_dataset_id).iterate_items():
    countries = ",".join(r["country"] for r in ad.get("regions") or [])
    copy = ad.get("headline") or "(shown as an image: " + str(ad.get("imageUrl")) + ")"
    print(f'{ad["advertiserName"]} | {ad["format"]} | last shown {ad["lastShown"]} | {countries} | {copy}')

# The SUMMARY record has a status per input and Google's range for the advertiser's total ads.
summary = client.key_value_store(run.default_key_value_store_id).get_record("SUMMARY")
if summary:
    print("SUMMARY:", summary["value"])
