#!/usr/bin/env python3
"""Sukuria vieną savarankišką index.html (veikia be interneto).
Naudojimas:  python3 tools/build.py   (iš repo šaknies)"""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
s = (R/"web/src.html").read_text(encoding="utf-8")
s = s.replace("/*D3*/", (R/"vendor/d3.min.js").read_text(encoding="utf-8"))
s = s.replace("/*TOPOJSON*/", (R/"vendor/topojson-client.min.js").read_text(encoding="utf-8"))
s = s.replace("/*MAPDATA*/", (R/"data/map.topo.json").read_text(encoding="utf-8"))
(R/"index.html").write_text(s, encoding="utf-8")
print("index.html", round(len(s)/1e6,2), "MB")

# ---- tv.html: tas pats žemėlapis TV ekranui + LRT Radijas fone (žr. web/tv.css, web/tv.js) ----
tv = s.replace("<title>Oro pavojus · Baltija</title>", "<title>Oro pavojus · TV</title>", 1)
tv = tv.replace("</head>", "<script>window.TV_MODE=1</script>\n<style>" + (R/"web/tv.css").read_text(encoding="utf-8") + "</style>\n</head>", 1)
tv = tv.replace("</body>", '<video id="radio-v" playsinline preload="none"></video>\n'
                '<div id="radio-ind" class="wait">📻 LRT Radijas · <b>jungiasi</b></div>\n'
                '<button id="radio-go" type="button">▶ Paspausk OK – įjungti LRT Radiją</button>\n'
                "<script>" + (R/"vendor/hls.light.min.js").read_text(encoding="utf-8") + "</script>\n"
                "<script>" + (R/"web/tv.js").read_text(encoding="utf-8") + "</script>\n</body>", 1)
(R/"tv.html").write_text(tv, encoding="utf-8")
print("tv.html", round(len(tv)/1e6,2), "MB")
