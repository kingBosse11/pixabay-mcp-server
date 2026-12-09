
import os
import json
import urllib.request
import urllib.parse

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

mcp = FastMCP(
    "Pixabay Video Search",
    stateless_http=True
)

@mcp.tool()
def search_pixabay_videos(query: str, per_page: int = 5) -> str:
    """Search Pixabay for professional stock videos."""

    api_key = os.environ.get("PIXABAY_API_KEY")

    if not api_key:
        return "Error: Pixabay API key is not configured."

    params = {
        "key": api_key,
        "q": query,
        "per_page": max(1, min(per_page, 10)),
        "safesearch": "true"
    }

    url = (
        "https://pixabay.com/api/videos/?"
        + urllib.parse.urlencode(params)
    )

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "PixabayMCP/1.0"}
        )

        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))

        videos = []

        for item in data.get("hits", []):
            videos.append({
                "id": item.get("id"),
                "tags": item.get("tags"),
                "duration": item.get("duration"),
                "preview": item.get("videos", {}).get("small", {}).get("url"),
                "video_url": item.get("videos", {}).get("medium", {}).get("url")
            })

        return json.dumps(videos, ensure_ascii=False)

    except Exception as error:
        return f"Pixabay search error: {str(error)}"


app = mcp.streamable_http_app(
    transport_security=TransportSecuritySettings(
        allowed_hosts=[
            "pixabay-mcp-server-bd5p.onrender.com",
            "pixabay-mcp-server-bd5p.onrender.com:*"
        ],
        allowed_origins=[
            "https://pixabay-mcp-server-bd5p.onrender.com"
        ]
    )
)
