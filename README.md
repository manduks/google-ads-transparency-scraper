# Google Ads Transparency Center Scraper (competitor ads by domain)

Get every ad an advertiser runs on Google (Search, YouTube, Display) from Google's public Ads Transparency Center: format, first and last date shown, the ad's image or YouTube video, the headline and description of text ads, and the countries where it ran. Search by website domain, advertiser id or advertiser name. It runs as the Apify actor [88apps/google-ads-transparency](https://apify.com/88apps/google-ads-transparency). Two things set it apart: you get the ad itself, not only metadata (with details on, text ads add headline, display URL, description and sitelinks, and video ads their YouTube link), and a monitor mode that returns only the ads that are new since your last run. Searching by domain (`allbirds.com`) returns ads from every advertiser that promotes that site.

**Run it on Apify:** https://apify.com/88apps/google-ads-transparency

This repository holds usage examples (Python and JavaScript). The actor runs on Apify; its source code is not here.

## What you get

- **Ads by website, advertiser id (`AR...`) or name**, most recent first.
- **The ad content.** Image and text ads have `imageUrl`. With `includeDetails: true`, text ads add `headline`, `displayUrl`, `description` and `sitelinks`; video ads add `youtubeVideoId` and `videoUrl`; every ad adds the countries where it was shown and its variations.
- **Monitor mode** (`mode: "new"`). The first run remembers the advertiser's current ads; each later run returns only ads that weren't there. Rows are saved all together or not at all, so a spending limit never makes you miss one.
- **Filters Google applies for you:** country (`region`), format (`text`, `image`, `video`) and date shown.
- **A status and a plain reason for every input** in the run's `SUMMARY`, with Google's own range for the advertiser's total ads.

## Quick start

1. Create an Apify account and copy your API token (Apify Console, Settings, API & Integrations).
2. Run one of the examples:

```bash
export APIFY_TOKEN=your_token

# Python
pip install "apify-client>=3"
python examples/run.py

# JavaScript (Node.js 18+)
npm install apify-client@3
node examples/run.mjs
```

The core of the Python example:

```python
import os
from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("88apps/google-ads-transparency").call(run_input={
    "advertisers": ["allbirds.com"],
    "format": "text",
    "includeDetails": True,
    "maxAdsPerAdvertiser": 30,
})
for ad in client.dataset(run.default_dataset_id).iterate_items():
    print(ad["advertiserName"], ad["format"], ad["lastShown"], ad.get("headline"))
```

## Sample output

A text ad with details. Field names are the actor's real output; the values below are samples.

```json
{
  "advertiserId": "AR00000000000000000001",
  "advertiserName": "Sample Advertiser Inc",
  "creativeId": "CR00000000000000000001",
  "format": "text",
  "firstShown": "2025-10-10T16:58:39.000Z",
  "lastShown": "2026-12-09T22:12:57.000Z",
  "imageUrl": null,
  "previewUrl": "https://displayads-formats.googleusercontent.com/ads/preview/content.js?sample",
  "adUrl": "https://adstransparency.google.com/advertiser/AR00000000000000000001/creative/CR00000000000000000001",
  "query": "example.com",
  "regions": [{ "country": "GB", "lastShown": "2026-12-09" }],
  "variationCount": 2,
  "variationImageUrls": [],
  "youtubeVideoId": null,
  "videoUrl": null,
  "headline": "Sample Headline - Sample Brand",
  "displayUrl": "www.example.com/sample",
  "description": "Sample ad description text.",
  "sitelinks": ["Sample Sitelink One", "Sample Sitelink Two"],
  "scrapedAt": "2026-12-10T08:00:00.000Z"
}
```

Without details, a row has the fields up to `query`, plus `scrapedAt`. `format` is `text`, `image` or `video`. If Google refuses an ad's details twice, the row has `detailsError` and is billed as a plain ad.

## Input

| Field | Type | Default | Notes |
|---|---|---|---|
| `advertisers` | array of strings | required | Names (`Nike`), advertiser ids (`AR16735076323512287233`), domains (`allbirds.com`) or Ads Transparency Center links. |
| `mode` | `all`, `new` | `all` | `new`: only ads that weren't there in your previous run. |
| `maxAdsPerAdvertiser` | integer | `200` | In monitor mode, this many most recent ads are checked each run. |
| `region` | string | empty (anywhere) | Two-letter country code (`US`, `MX`, `GB`). |
| `format` | `all`, `text`, `image`, `video` | `all` | Text = Search, image = Display, video = YouTube. |
| `shownSince` | string | none | A date or a period (`30 days`). |
| `shownUntil` | string | none | A date. |
| `includeDetails` | boolean | `false` | Countries, variations, YouTube link and text-ad copy. Billed as a different event. |
| `historyStoreName` | string | `google-ads-transparency-history` | Monitor mode: remembers which ads were seen. One name per project. |
| `maxConcurrency` | integer 1-10 | `3` | Advertisers in parallel. |
| `proxyConfiguration` | object | Apify proxy | |

**About names:** Google lists many advertisers with similar names. The actor uses the whole-word match with the most ads, says which one in the summary and lists the others in `otherMatches`. For a brand, use its website domain or its `AR` id.

## Price

- USD 1.00 per 1,000 ads (USD 0.001 each)
- USD 2.00 per 1,000 ads with details (used instead of the plain price when `includeDetails` is on)
- An ad returned for two of your inputs is saved and billed once per run.
- Monitor mode: the first run (the starting point) saves no rows.

Pass a maximum charge per run (`max_total_charge_usd` in Python, `maxTotalChargeUsd` in JavaScript) and the actor stops there. Check the [Store page](https://apify.com/88apps/google-ads-transparency) for the current price.

## Ready-made examples on Apify

- [See every Google ad a competitor runs, by domain](https://apify.com/88apps/google-ads-transparency/examples/competitor-google-ads-by-domain)
- [Google Search ad copy: headlines and descriptions](https://apify.com/88apps/google-ads-transparency/examples/google-search-ad-copy-headlines)
- [Get alerted when a competitor launches new Google ads](https://apify.com/88apps/google-ads-transparency/examples/monitor-competitor-new-google-ads)

## FAQ

**How do I see all the Google ads a competitor is running?**
Put the competitor's website domain in `advertisers`. You get the ads of every advertiser that promotes that site, most recent first.

**How do I get the headline and description of a competitor's Search ads?**
Set `format: "text"` and `includeDetails: true`. Google shows some text ads only as a picture; those rows keep `imageUrl` and have no headline.

**Can I get alerted when a competitor launches new ads?**
Yes. Set `mode: "new"` and schedule the run. The first run saves the starting point; later runs return only new ads. Connect an Apify integration (Slack, email, webhook) to get them.

**Can I search by brand name?**
Yes, but names are ambiguous in the Ads Transparency Center. The summary says which advertiser was used and lists the others in `otherMatches`. A domain or `AR` id is exact.

**Does it download the video files?**
No. Video rows give the YouTube link, not the file.

## Limits

- Many text ads are shown by Google as a picture of the ad. Those rows have `imageUrl`, and the copy only when Google's preview carries it.
- Google throttles heavy use from one IP. If a run reports HTTP 429, lower `maxConcurrency`.
- Totals in the summary (`totalAdsAtLeast`, `totalAdsAtMost`) are Google's own ranges.

## Related

- [app-store-google-play-reviews-scraper](https://github.com/manduks/app-store-google-play-reviews-scraper): App Store and Google Play reviews, every country, no 500 cap
- [app-store-keyword-rank-tracker](https://github.com/manduks/app-store-keyword-rank-tracker): App Store and Google Play keyword ranks per country
- [shopify-products-scraper](https://github.com/manduks/shopify-products-scraper): Shopify catalogs and price and stock changes
- [telegram-channel-scraper](https://github.com/manduks/telegram-channel-scraper): posts, views and reactions from public Telegram channels
- [website-contact-details-extractor](https://github.com/manduks/website-contact-details-extractor): emails, phones and social profiles per website
- [youtube-transcript-scraper](https://github.com/manduks/youtube-transcript-scraper): transcripts of YouTube videos, playlists and channels

## License

MIT for the code in this repository. See [LICENSE](LICENSE).
