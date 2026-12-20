# import json
# from urllib.request import Request, urlopen

# def post_slack(webhook_url, message):
#     if not webhook_url:
#         return False
#     payload = json.dumps({"text": message}).encode("utf-8")
#     request = Request(webhook_url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
#     with urlopen(request, timeout=10) as response:
#         return 200 <= response.status < 300

import json
import logging
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

logger = logging.getLogger(__name__)


def post_slack(webhook_url, message):
    if not webhook_url:
        logger.warning("Slack webhook URL is not configured.")
        return False

    payload = json.dumps({"text": message}).encode("utf-8")

    request = Request(
        webhook_url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urlopen(request, timeout=10) as response:
            return 200 <= response.status < 300

    except HTTPError as error:
        logger.error("Slack HTTP error: %s", error.code)
        return False

    except (URLError, TimeoutError, OSError) as error:
        logger.error("Slack connection error: %s", error)
        return False
