from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, build_opener


class FeedRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urlsplit(newurl).scheme not in {"http", "https"}:
            raise ValueError("Unsupported feed location")
        return super().redirect_request(req, fp, code, msg, headers, newurl)

MAX_BYTES = 4096


def read_feed(url):
    if urlsplit(url).scheme not in {"http", "https"}:
        raise ValueError("Unsupported feed location")
    with build_opener(FeedRedirect()).open(url, timeout=1) as response:
        content = response.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise ValueError("Feed too large")
    return content.decode("utf-8")


def headlines(url):
    rows = read_feed(url).splitlines()
    return [row.strip() for row in rows if row.strip()]


def first_headline(url):
    rows = headlines(url)
    return rows[0] if rows else ""
