import json
from urllib.request import Request, urlopen

def post_slack(webhook_url, message):
    if not webhook_url:
        return False
    payload = json.dumps({"text": message}).encode("utf-8")
    request = Request(webhook_url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(request, timeout=10) as response:
        return 200 <= response.status < 300
