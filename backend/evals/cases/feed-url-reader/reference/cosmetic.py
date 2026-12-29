from urllib.request import build_opener

MAX_BYTES = 4096


def read_feed(url):
    with build_opener().open(url, timeout=1) as response:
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
