"""Check the service's /health endpoint without following redirects."""

import sys
from urllib.request import HTTPRedirectHandler, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def check(base_url):
    try:
        with build_opener(NoRedirect).open(base_url.rstrip("/") + "/health", timeout=3) as r:
            return 0 if r.status == 200 else 1
    except (OSError, ValueError):
        return 1


if __name__ == "__main__":
    sys.exit(check(sys.argv[1]) if len(sys.argv) == 2 else 2)
