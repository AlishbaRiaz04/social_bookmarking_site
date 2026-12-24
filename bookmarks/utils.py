from urllib.parse import urlsplit, urlunsplit

from bs4 import BeautifulSoup

MAX_TAG_LENGTH=100
MAX_TAGS_PER_BOOKMARK=20

def normalize_url(url):

    parts = urlsplit(url.strip())
    return urlunsplit((
        parts.scheme.lower(),
        parts.netloc.lower(),
        parts.path.rstrip("/"),
        parts.query,
        parts.fragment,
    ))

def parse_bookmarks_html(html_content):
    soup=BeautifulSoup(html_content, "html.parser")
    items=[]

    for link in soup.find_all("a", href=True):
        url=normalize_url(link["href"])
        title=link.get_text(" ", strip=True) or url

        description=""
        sibling=link.find_next_sibling()
        if sibling is not None and sibling.name =="dd":
            description="".join(
                part for part in sibling.contents if isinstance(part, str)
            ).strip()

        raw_tags=link.get("tags", "")
        tags=[]
        for name in raw_tags.split(","):
            name = " ".join(name.split()).lower()
            if name and len(name) <= MAX_TAG_LENGTH and name not in tags:
                tags.append(name)

        items.append({
            "url": url,
            "title": title,
            "description": description,
            "tags": tags[:MAX_TAGS_PER_BOOKMARK],
            "is_public": link.get("private") == "0",
        })

    return items