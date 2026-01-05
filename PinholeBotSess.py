#!/usr/bin/python3


import requests
import time
import random
import atprotoSessLib
from dateutil import parser

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


repost_period = 14400
tcp_delay     = 5000
token         = None
public_ep     = True
posts_limit   = 20

hashtag_arr = [
    "#pinhole",
    "#stenope",
    "#solargraphy",
    "#pinholephotography",
    "#pinholephoto",
    "#pinholeart",
    "#pinholecamera",
    "#longexposure",
    "#holga",
    "#ondupinhole",
    "#lomography",
    "#cameraobscura",
    "@pinholebot.klosko.net"
]

bsky_user  = "Replace with your BlueSky ID/name"
bsky_pass  = "Generete unique pass at https://bsky.app/settings/app-passwords"
token_file = "/path/to/tokens.json"

ts = int(time.time())

def strposa(haystack: str, needles: list, offset: int = 0) -> bool:
    haystack = haystack.lower()
    for needle in needles:
        if haystack.find(needle.lower(), offset) != -1:
            return True  # stop on first true result
    return False

session = requests.Session()
retry = Retry(connect=3, backoff_factor=0.5)
adapter = HTTPAdapter(max_retries=retry)
session.mount('http://', adapter)
session.mount('https://', adapter)

# Get followers
followers = atprotoSessLib.get_followers(session, token, bsky_user, tcp_delay, public_ep)
if not followers:
    print("No followers found")
    exit()

# Iterate through followers
for follower in followers:
    actor_did = follower["did"]
    time.sleep(random.randint(3, 7))
    print(f"Proceed posts from @{follower['handle']}")
    
    posts = atprotoSessLib.get_posts(session, token, actor_did, posts_limit, tcp_delay, public_ep)
    if not posts:
        print(f"No posts from {follower['handle']} found")
    else:
        for post in reversed(posts):
            content = post["post"]["record"]["text"]
            post_uri = post["post"]["uri"]
            cid = post["post"]["cid"]
            try:
                created_at = parser.isoparse(post["post"]["record"]["createdAt"])
                timestamp = int(created_at.timestamp())
            except ValueError as e:
              print("err")
#            created_at = int(time.mktime(time.strptime(post["post"]["record"]["createdAt"], "%Y-%m-%dT%H:%M:%S.%fZ")))
            time_diff = ts - timestamp
            
            # Filter by hashtag
            if time_diff <= repost_period and strposa(content, hashtag_arr):
                # Login and get auth token
                if not token:
                    time.sleep(random.randint(1, 3))
                    token = atprotoSessLib.login(session, bsky_user, bsky_pass, tcp_delay, token_file)
                
                if not token:
                    print("Auth Error")
                    exit()
                
                repost_response = atprotoSessLib.repost_post(session, token, bsky_user, post_uri, cid, tcp_delay)
                print(f"Repost: @{follower['handle']} : {content}")
