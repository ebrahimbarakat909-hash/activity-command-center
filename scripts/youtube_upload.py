#!/usr/bin/env python3
"""Upload a video to YouTube via Data API v3, stdlib only.

Needs env: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.
Upload is resumable (single PUT, fine up to 256 MB); privacy defaults to unlisted.
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request

TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"


def access_token() -> str:
    body = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"],
        "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode()
    req = urllib.request.Request(TOKEN_URL, data=body)
    with urllib.request.urlopen(req) as r:
        return json.load(r)["access_token"]


def upload(path: str, title: str, description: str, privacy: str) -> str:
    token = access_token()
    meta = {
        "snippet": {
            "title": title,
            "description": description,
            "categoryId": "28",  # Science & Technology
        },
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False},
    }
    req = urllib.request.Request(
        UPLOAD_URL,
        data=json.dumps(meta).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=UTF-8",
        },
    )
    with urllib.request.urlopen(req) as r:
        session_url = r.headers["Location"]

    with open(path, "rb") as f:
        data = f.read()
    put = urllib.request.Request(
        session_url,
        data=data,
        method="PUT",
        headers={"Content-Type": "video/mp4", "Content-Length": str(len(data))},
    )
    with urllib.request.urlopen(put) as r:
        vid = json.load(r)["id"]
    return f"https://www.youtube.com/watch?v={vid}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--title", default=None)
    ap.add_argument("--description", default="")
    ap.add_argument("--privacy", default="unlisted",
                    choices=["private", "unlisted", "public"])
    args = ap.parse_args()
    title = args.title or os.path.splitext(os.path.basename(args.file))[0]
    url = upload(args.file, title, args.description, args.privacy)
    print(f"uploaded: {url}")


if __name__ == "__main__":
    try:
        main()
    except KeyError as e:
        sys.exit(f"missing env var: {e}")
