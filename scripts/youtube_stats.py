#!/usr/bin/env python3
"""Fetch channel + per-video YouTube stats into docs/data/stats.json.

Needs env: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.
Without secrets it writes a pending stub so the workflow stays green.
"""
import argparse
import datetime
import json
import os
import urllib.parse
import urllib.request

API = "https://www.googleapis.com/youtube/v3"


def access_token() -> str:
    body = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"],
        "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode()
    with urllib.request.urlopen(urllib.request.Request(TOKEN_URL, data=body)) as r:
        return json.load(r)["access_token"]


TOKEN_URL = "https://oauth2.googleapis.com/token"


def get(token: str, path: str, **params) -> dict:
    url = f"{API}/{path}?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def collect() -> dict:
    token = access_token()
    ch = get(token, "channels", part="statistics,contentDetails", mine="true")["items"][0]
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    items = get(token, "playlistItems", part="snippet", playlistId=uploads,
                maxResults="25")["items"]
    ids = ",".join(i["snippet"]["resourceId"]["videoId"] for i in items)
    vids = {v["id"]: v for v in get(token, "videos", part="statistics,snippet",
                                    id=ids)["items"]} if ids else {}
    videos = [{
        "id": v["id"],
        "title": v["snippet"]["title"],
        "published_at": v["snippet"]["publishedAt"],
        "url": f"https://www.youtube.com/watch?v={v['id']}",
        "views": int(v["statistics"].get("viewCount", 0)),
        "likes": int(v["statistics"].get("likeCount", 0)),
        "comments": int(v["statistics"].get("commentCount", 0)),
    } for v in vids.values()]
    videos.sort(key=lambda v: v["published_at"], reverse=True)
    s = ch["statistics"]
    return {
        "status": "ok",
        "fetched_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "channel": {
            "subscribers": int(s.get("subscriberCount", 0)),
            "total_views": int(s.get("viewCount", 0)),
            "video_count": int(s.get("videoCount", 0)),
        },
        "videos": videos,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="docs/data/stats.json")
    args = ap.parse_args()
    if not os.environ.get("YT_CLIENT_ID"):
        data = {"status": "pending",
                "note": "YouTube secrets not configured yet"}
    else:
        data = collect()
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"wrote {args.out} ({data['status']})")


if __name__ == "__main__":
    main()
