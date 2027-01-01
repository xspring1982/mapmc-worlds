#!/usr/bin/env python3
"""Rebuild the README gallery, maps/README.md, server/README.md and server/cities.geojson from data/*.json."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
maps = json.loads((ROOT / "data/maps.json").read_text())
cities = json.loads((ROOT / "data/server-cities.json").read_text())


def mb(size):
    return f"{size / 1e6:.1f} MB"


def card(m, prefix):
    return (
        f'<td width="33%" valign="top"><a href="{m["page"]}"><img src="{prefix}{m["image"]}" alt="{m["name"]} in Minecraft"></a><br>'
        f'<b>{m["name"]}</b><br>{m["city"]}, {m["country"]}<br>'
        f'<a href="{m["download"]}">Download</a> ({mb(m["sizeBytes"])}) · <a href="{m["page"]}">More pictures</a></td>'
    )


def grid(items, prefix="../"):
    rows = [items[i : i + 3] for i in range(0, len(items), 3)]
    return "<table>\n" + "\n".join(
        "<tr>\n" + "\n".join(card(m, prefix) for m in row) + "\n</tr>" for row in rows
    ) + "\n</table>\n"


out = [
    f"# {len(maps)} landmark maps\n",
    "All maps are for Java Edition and were made for Minecraft 1.21.4. Downloads are free and need no account. "
    "[How to install a map](../README.md#install-a-map)\n",
]
for region in ("Europe", "Asia and Oceania", "Americas"):
    group = sorted((m for m in maps if m["region"] == region), key=lambda m: (m["city"], m["name"]))
    out.append(f"## {region}\n\n{grid(group)}")
out.append("## Check your download\n\nCompare the SHA-256 of the ZIP with this table.\n\n| Map | SHA-256 |\n|---|---|")
out += [f'| {m["name"]} | `{m["sha256"]}` |' for m in sorted(maps, key=lambda m: m["name"])]
(ROOT / "maps/README.md").write_text("\n".join(out) + "\n")

lines = [
    f"# {len(cities)} real cities on the MapMC server\n",
    "Walk through these cities with other players. The server is free to join on Java and Bedrock.\n",
    "```text\nJava      mapmc.app\nBedrock   bedrock.mapmc.app   port 19132\n```\n",
    "You start in Paris, close to the Eiffel Tower. [Step-by-step help for each device](https://mapmc.app/play?utm_source=github)\n",
    "<table>\n<tr>\n"
    + "\n".join(
        f'<td width="25%"><img src="../images/server-{f}.webp" alt="{n} on the MapMC server"><br><b>{n}</b></td>'
        for f, n in (("london", "London"), ("new-york", "New York"), ("tokyo", "Tokyo"), ("berlin", "Berlin"))
    )
    + "\n</tr>\n</table>\n",
    "See them all on a map: [cities.geojson](cities.geojson)\n",
    "| City | Coordinates |\n|---|---|",
]
lines += [
    f'| {c["name"]} | [{c["lat"]}, {c["lon"]}](https://www.openstreetmap.org/?mlat={c["lat"]}&mlon={c["lon"]}#map=14/{c["lat"]}/{c["lon"]}) |'
    for c in sorted(cities, key=lambda c: c["name"])
]
lines.append("\nCoordinates are city reference points, not the edges of the built area.\n\n"
             "Is your city missing? [Vote for it](https://mapmc.app/play?utm_source=github) or [ask for it here](https://github.com/xspring1982/mapmc-worlds/issues/new/choose).")
(ROOT / "server/README.md").write_text("\n".join(lines) + "\n")

(ROOT / "server/cities.geojson").write_text(json.dumps({
    "type": "FeatureCollection",
    "features": [
        {"type": "Feature", "properties": {"name": c["name"]},
         "geometry": {"type": "Point", "coordinates": [c["lon"], c["lat"]]}}
        for c in cities
    ],
}, ensure_ascii=False, indent=1) + "\n")
FEATURED = ["london-westminster", "sydney-opera-house-royal-botanic-garden", "salzburg-hohensalzburg-old-town",
            "budapest-parliament", "florence-duomo", "tokyo-tower-shiba-park",
            "machu-picchu-citadel", "berlin-brandenburg-pariser-platz", "bern-bundesplatz-old-town"]
by_slug = {m["slug"]: m for m in maps}
readme = ROOT / "README.md"
start, end = "<!-- featured:start -->", "<!-- featured:end -->"
text = readme.read_text()
head, rest = text.split(start)
readme.write_text(head + start + "\n" + grid([by_slug[s] for s in FEATURED], "") + end + rest.split(end)[1])

print(len(maps), "maps,", len(cities), "cities")
