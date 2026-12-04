# Activity Command Center

Automated video pipeline + public dashboard.

Daily: render a video on GitHub Actions, upload it to YouTube, pull channel stats,
and refresh the dashboard (GitHub Pages from `docs/`).

## Structure

- `.github/workflows/daily.yml` - the pipeline (schedule + manual run)
- `render/render.py` - video renderer (placeholder now; the 3D renderer plugs in here)
- `scripts/youtube_upload.py` - resumable YouTube upload via Data API v3 (stdlib only)
- `scripts/youtube_stats.py` - pulls channel + per-video stats into `docs/data/stats.json`
- `docs/` - the dashboard (Arabic, RTL), served by GitHub Pages

## One-time setup

1. Google Cloud Console: create a project, enable **YouTube Data API v3**.
2. OAuth consent screen: External, add scope `youtube.upload` + `youtube.readonly`,
   then **publish the app to Production** (otherwise the refresh token dies every 7 days).
3. Create OAuth credentials (Web application), note client ID + secret.
4. Get a refresh token for the channel owner's Google account (OAuth playground or
   `scripts/` helper) with scopes `youtube.upload youtube.readonly yt-analytics.readonly`.
5. Repo Settings > Secrets and variables > Actions, add:

   | Secret             | What it is                              |
   |--------------------|------------------------------------------|
   | `YT_CLIENT_ID`     | OAuth client ID                          |
   | `YT_CLIENT_SECRET` | OAuth client secret                      |
   | `YT_REFRESH_TOKEN` | Refresh token for the channel account    |

   Later, when those apps exist:

   | Secret               | What it is                                |
   |----------------------|-------------------------------------------|
   | `FB_PAGE_ID`         | Facebook Page ID (Page: "Beam Services")  |
   | `FB_PAGE_ACCESS_TOKEN` | Long-lived page token for the Page      |
   | `TIKTOK_ACCESS_TOKEN` | TikTok Content Posting API token         |

6. Repo Settings > Pages: source = Deploy from a branch, branch `main`, folder `/docs`.
7. Run the workflow manually once (Actions > Daily video pipeline > Run workflow) to test.
   Uploads default to **unlisted** until secrets and privacy are confirmed.

## Notes

- YouTube API quota: 10,000 units/day default; one upload costs 1,600 (~6 uploads/day).
- TikTok and Facebook uploaders plug in as extra jobs once their app credentials exist.
  TikTok's Content Posting API posts private drafts until the app is approved.
  Facebook is Graph API only (no browser automation - account-lock risk). The Page is
  "Beam Services": https://www.facebook.com/share/1GA1E9vpd6/ (resolve the numeric Page
  ID during Meta app setup).
- Never commit secrets. All credentials live in GitHub Actions secrets.
