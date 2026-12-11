// Get a competitor's Google Search ads with the 88apps/google-ads-transparency actor on Apify.
//
// Store page: https://apify.com/88apps/google-ads-transparency
//
// Setup:
//   npm install apify-client@3
//   export APIFY_TOKEN=your_token   # Apify Console > Settings > API & Integrations
//
// Run:
//   node run.mjs
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });

// The 30 most recent text (Search) ads that promote allbirds.com, with headline, description and countries.
// For new ads only, use "mode": "new" and run it on a schedule.
const input = {
    "advertisers": ["allbirds.com"],
    "format": "text",
    "includeDetails": true,
    "maxAdsPerAdvertiser": 30
};

// Starts the actor and waits for it to finish. USD 0.002 per ad with details: 30 ads = USD 0.06.
const run = await client.actor('88apps/google-ads-transparency').call(input, { maxTotalChargeUsd: 0.1 });
console.log(`Run ${run.id} finished with status ${run.status}`);

for await (const ad of client.dataset(run.defaultDatasetId).listItems({ chunkSize: 1000 })) {
    const countries = (ad.regions ?? []).map((r) => r.country).join(',');
    const copy = ad.headline ?? `(shown as an image: ${ad.imageUrl})`;
    console.log(`${ad.advertiserName} | ${ad.format} | last shown ${ad.lastShown} | ${countries} | ${copy}`);
}

// The SUMMARY record has a status per input and Google's range for the advertiser's total ads.
const summary = await client.keyValueStore(run.defaultKeyValueStoreId).getRecord('SUMMARY');
if (summary) console.log('SUMMARY:', JSON.stringify(summary.value));
