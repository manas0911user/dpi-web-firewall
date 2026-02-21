from mitmproxy import http

BLOCKED = [
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "googlevideo.com",
    "ytimg.com",
    "youtubei.googleapis.com",
    "i.ytimg.com"
]

def request(flow: http.HTTPFlow):
    host = flow.request.pretty_host.lower()
    print("REQUEST:", host)

    if any(domain in host for domain in BLOCKED):
        print("BLOCKED:", host)
        flow.response = http.Response.make(
            200,
            b"Blocked by DPI Firewall",
            {"Content-Type": "text/plain"}
        )