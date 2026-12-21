#!/usr/bin/env python3
import argparse
import collections
import concurrent.futures as cf
import json
import re
import secrets
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_seo as A

UA = "Mozilla/5.0 (compatible; seo-optimize-crawl/1.0)"
LOC_RE = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>")
MAX_BODY = 3_000_000
A_RE = re.compile(r"<a\s+([^>]*)>(.*?)</a>", re.DOTALL | re.IGNORECASE)
IMG_ALT_RE = re.compile(r"""<img[^>]*\salt=["']([^"']*)["']""", re.IGNORECASE)
BUTTON_RE = re.compile(r"<button\b([^>]*)>(.*?)</button>", re.DOTALL | re.IGNORECASE)
IMG_RE = re.compile(r"<img\b([^>]*)>", re.IGNORECASE)
NAME_ATTRS = ("aria-label", "aria-labelledby", "title")
MAX_UNNAMED = 10
SKIP_SCHEMES = ("mailto:", "tel:", "javascript:", "data:", "#")
DEEP_DEPTH = 4
GENERIC_ANCHORS_PATH = Path(__file__).resolve().parent.parent / "references" / "jsons" / "generic_anchors.json"
try:
    GENERIC_ANCHORS = {a.lower() for a in json.loads(GENERIC_ANCHORS_PATH.read_text(encoding="utf-8"))}
except (OSError, json.JSONDecodeError) as e:
    raise SystemExit(f"[Internal] {GENERIC_ANCHORS_PATH.name}: {e}")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


NO_FOLLOW = urllib.request.build_opener(NoRedirect)


def fetch(url, follow=True):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        r = (urllib.request.urlopen if follow else NO_FOLLOW.open)(req, timeout=20)
        return {"status": r.status, "url": r.geturl(), "ctype": r.headers.get("Content-Type", ""), "link": ", ".join(r.headers.get_all("Link") or []), "location": "", "body": r.read(MAX_BODY).decode("utf-8", "replace")}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "url": url, "ctype": e.headers.get("Content-Type", ""), "link": ", ".join(e.headers.get_all("Link") or []), "location": e.headers.get("Location", ""), "body": ""}
    except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
        return {"status": 0, "url": url, "ctype": "", "link": "", "location": "", "body": "", "error": f"[Unavailable] {url}: {e}"}


def hop(url):
    first = fetch(url, follow=False)
    out = {"url": url, "status": first["status"], "ctype": first["ctype"], "location": urllib.parse.urljoin(url, first["location"]) if first["location"] else ""}
    if first["status"] in (301, 302, 303, 307, 308):
        final = fetch(url)
        out["final"] = final["url"]
        out["final_status"] = final["status"]
        out["to_root"] = urllib.parse.urlparse(final["url"]).path in ("", "/") and urllib.parse.urlparse(url).path not in ("", "/", "/index.html")
    if "error" in first:
        out["error"] = first["error"]
    return out


def sitemap_urls(origin, robots_body):
    host = urllib.parse.urlparse(origin).hostname
    queue = [s.strip() for s in A.SITEMAP_DIRECTIVE_RE.findall(robots_body)] or [f"{origin}/sitemap.xml"]
    seen, urls, foreign, sources = set(), [], collections.Counter(), []
    while queue:
        sm = queue.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        r = fetch(sm)
        sources.append({"url": sm, "status": r["status"], "priority": "<priority>" in r["body"], "changefreq": "<changefreq>" in r["body"], "lastmod": "<lastmod>" in r["body"]})
        locs = LOC_RE.findall(r["body"])
        if "<sitemapindex" in r["body"]:
            for loc in locs:
                if urllib.parse.urlparse(loc).hostname == host:
                    queue.append(loc)
                else:
                    foreign[urllib.parse.urlparse(loc).hostname] += 1
            continue
        for loc in locs:
            if urllib.parse.urlparse(loc).hostname == host:
                urls.append(loc)
            else:
                foreign[urllib.parse.urlparse(loc).hostname] += 1
    return list(dict.fromkeys(urls)), sources, dict(foreign)


def anchors(base, body):
    host = urllib.parse.urlparse(base).hostname
    out = []
    for attrs, inner in A_RE.findall(body):
        href = A._attrs(attrs).get("href", "").strip()
        if not href or href.lower().startswith(SKIP_SCHEMES):
            continue
        target = urllib.parse.urldefrag(urllib.parse.urljoin(base, href))[0]
        if urllib.parse.urlparse(target).hostname != host:
            continue
        text = " ".join(A._strip_tags(inner).split())
        if not text and (m := IMG_ALT_RE.search(inner)):
            text = m.group(1).strip()
        out.append({"href": target, "text": text})
    return out


def unnamed_controls(body):
    out = collections.Counter()
    samples = []

    def note(kind, raw):
        out[kind] += 1
        if len(samples) < MAX_UNNAMED:
            samples.append({"kind": kind, "html": " ".join(raw.split())[:160]})

    def named(attrs, inner):
        if any(attrs.get(k, "").strip() for k in NAME_ATTRS):
            return True
        if " ".join(A._strip_tags(inner).split()):
            return True
        return bool((m := IMG_ALT_RE.search(inner)) and m.group(1).strip())

    for m in BUTTON_RE.finditer(body):
        attrs = A._attrs(m.group(1))
        if attrs.get("aria-hidden") != "true" and not named(attrs, m.group(2)):
            note("button", m.group(0))
    for m in A_RE.finditer(body):
        attrs = A._attrs(m.group(1))
        if attrs.get("href") and attrs.get("aria-hidden") != "true" and not named(attrs, m.group(2)):
            note("link", m.group(0))
    for m in IMG_RE.finditer(body):
        if "alt" not in A._attrs(m.group(1)):
            note("img_no_alt", m.group(0))
    return {"counts": dict(out), "samples": samples}


def page(url):
    h = hop(url)
    if h["status"] != 200:
        return h
    r = fetch(url)
    info = asdict(A.parse_html_text(r["body"], url))
    info["_links"] = anchors(r["url"], r["body"])
    info["unnamed_controls"] = unnamed_controls(r["body"])
    links = [A._attrs(f) for f in A.LINK_RE.findall(r["body"])]
    info.update(h)
    info["x_default"] = any(l.get("hreflang", "").lower() == "x-default" for l in links)
    info["markdown_alternate"] = next((l.get("href", "") for l in links if l.get("type") == "text/markdown"), "")
    info["describedby"] = any(l.get("rel", "").lower() == "describedby" for l in links)
    info["icon"] = [l.get("href", "") for l in links if "icon" in l.get("rel", "").lower()]
    return info


def probes(origin, urls):
    sample = next((u for u in urls if urllib.parse.urlparse(u).path not in ("", "/")), "")
    targets = {
        "missing_page": f"{origin}/__seo-probe-{secrets.token_hex(4)}",
        "http_root": origin.replace("https://", "http://", 1) + "/",
        "index_html": f"{origin}/index.html",
    }
    if sample:
        path = urllib.parse.urlparse(sample).path
        targets["slash_variant"] = sample[:-1] if path.endswith("/") else sample + "/"
        targets["html_variant"] = sample.rstrip("/") + ".html"
    with cf.ThreadPoolExecutor(8) as ex:
        return dict(zip(targets, ex.map(hop, targets.values())))


def agent_discovery(origin):
    paths = {
        "api_catalog": "/.well-known/api-catalog",
        "auth_md": "/auth.md",
        "oauth_protected_resource": "/.well-known/oauth-protected-resource",
        "oauth_authorization_server": "/.well-known/oauth-authorization-server",
        "openapi_json": "/openapi.json",
    }
    with cf.ThreadPoolExecutor(8) as ex:
        res = dict(zip(paths, ex.map(lambda p: fetch(origin + p, follow=False), paths.values())))
    home = fetch(f"{origin}/")
    out = {"home_link_header": home["link"]}
    for k, r in res.items():
        out[k] = {"status": r["status"], "ctype": r["ctype"], "link": r["link"], "head": r["body"][:300]}
    return out


def composition(urls):
    groups = collections.Counter()
    for u in urls:
        parts = [p for p in urllib.parse.urlparse(u).path.split("/") if p]
        if parts and parts[0] in ("zh", "en", "ja"):
            parts = parts[1:]
        groups["/" + "/".join(parts[:-1][:2])] += 1
    total = len(urls) or 1
    return [{"prefix": k, "count": v, "share": round(v / total, 3)} for k, v in groups.most_common(10)]


def link_graph(origin, pages, sitemap):
    crawled = {p["url"]: p for p in pages}
    edges = {u: p.pop("_links", []) for u, p in crawled.items()}
    targets = sorted({l["href"] for ls in edges.values() for l in ls} - crawled.keys())
    with cf.ThreadPoolExecutor(16) as ex:
        extra = dict(zip(targets, ex.map(hop, targets)))
    status = {u: {"status": p["status"], "final": p.get("final", ""), "ctype": p.get("ctype", "")} for u, p in crawled.items()}
    status.update({u: {"status": h["status"], "final": h.get("final", ""), "ctype": h.get("ctype", "")} for u, h in extra.items()})

    broken, redirected, generic = [], [], []
    inlinks = collections.Counter()
    adj = collections.defaultdict(set)
    for src, links in edges.items():
        for l in links:
            st = status.get(l["href"], {})
            dst = st.get("final") or l["href"]
            if st.get("status") in (301, 302, 303, 307, 308):
                redirected.append({"from": src, "href": l["href"], "status": st["status"], "final": dst, "text": l["text"]})
            elif not st.get("status") or st["status"] >= 400:
                broken.append({"from": src, "href": l["href"], "status": st.get("status", 0), "text": l["text"]})
                continue
            if dst != src and (st.get("status") != 200 or "html" in st.get("ctype", "")):
                adj[src].add(dst)
            if l["text"].lower() in GENERIC_ANCHORS or not l["text"]:
                generic.append({"from": src, "href": l["href"], "text": l["text"]})
    for src, dsts in adj.items():
        for d in dsts:
            inlinks[d] += 1

    root = f"{origin}/"
    depth, queue = {root: 0}, collections.deque([root])
    while queue:
        u = queue.popleft()
        for d in adj.get(u, ()):
            if d not in depth:
                depth[d] = depth[u] + 1
                queue.append(d)

    for u, p in crawled.items():
        p["inlinks"] = inlinks.get(u, 0)
        p["outlinks"] = len(adj.get(u, ()))
        p["depth"] = depth.get(u)
    ok = [u for u, p in crawled.items() if p["status"] == 200]
    linked = set(depth) | {d for ds in adj.values() for d in ds}
    return {
        "depth_distribution": dict(sorted(collections.Counter(str(depth.get(u, "unreachable")) for u in ok).items())),
        "orphans": sorted(u for u in ok if u != root and u not in linked),
        "unreachable_from_root": sorted(u for u in ok if u not in depth),
        "deep_pages": sorted((u for u in ok if (depth.get(u) or 0) >= DEEP_DEPTH), key=lambda u: -depth[u]),
        "linked_not_in_sitemap": sorted(u for u in linked if u in extra and extra[u]["status"] == 200 and "html" in extra[u]["ctype"] and u not in sitemap),
        "broken_links": broken,
        "redirected_links": redirected,
        "generic_anchors": generic,
        "top_inlinks": [{"url": u, "inlinks": n} for u, n in inlinks.most_common(10)],
    }


def main():
    ap = argparse.ArgumentParser(description="Crawl one live host: sitemap URLs, redirects, head tags, 404/redirect probes, legacy URLs and the internal link graph")
    ap.add_argument("origin", help="https://host of the site; other hosts in its sitemaps are counted, not crawled")
    ap.add_argument("--legacy", help="file with one old URL or path per line, e.g. derived from git history")
    ap.add_argument("--limit", type=int, default=2000, help="max sitemap URLs to crawl")
    args = ap.parse_args()

    origin = args.origin.rstrip("/")
    if not origin.startswith(("http://", "https://")):
        print(f"[Invalid] origin: {args.origin!r} must start with https://", file=sys.stderr)
        sys.exit(1)
    robots = fetch(f"{origin}/robots.txt")
    urls, sources, foreign = sitemap_urls(origin, robots["body"])
    crawl = list(dict.fromkeys([f"{origin}/"] + urls))[: args.limit]
    with cf.ThreadPoolExecutor(16) as ex:
        pages = list(ex.map(page, crawl))

    legacy = []
    if args.legacy:
        try:
            lines = [l.strip() for l in Path(args.legacy).read_text(encoding="utf-8").splitlines() if l.strip()]
        except OSError as e:
            print(f"[Not found] legacy: {e}", file=sys.stderr)
            sys.exit(1)
        olds = [l if l.startswith("http") else origin + "/" + l.lstrip("/") for l in lines]
        with cf.ThreadPoolExecutor(16) as ex:
            legacy = list(ex.map(hop, olds))

    graph = link_graph(origin, pages, set(urls))
    status = collections.Counter(p["status"] for p in pages)
    print(json.dumps({
        "origin": origin,
        "robots_txt": {"status": robots["status"], "body": robots["body"][:4000]},
        "sitemaps": sources,
        "sitemap_url_count": len(urls),
        "foreign_hosts_in_sitemaps": foreign,
        "truncated": len(urls) + 1 > args.limit,
        "status_counts": {str(k): v for k, v in status.items()},
        "composition": composition(urls),
        "probes": probes(origin, urls),
        "legacy": legacy,
        "links": graph,
        "agent_discovery": agent_discovery(origin),
        "pages": pages,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
