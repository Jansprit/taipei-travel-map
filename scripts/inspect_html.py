# -*- coding: utf-8 -*-
"""Inspect the built HTML around the layer panel and check the script for syntax errors."""
import io, re, subprocess, sys

p = r"E:\MiniMax_Desktop\Work01\Taipei Travel\台北3D旅行地圖.html"
s = io.open(p, encoding="utf-8").read()

i = s.find('id="layerpop"')
print("---- html around layerpop ----")
print(s[max(0, i-300):i+800])

m = re.search(r"<script>\n(.*)\n</script>", s, re.S)
js = m.group(1) if m else ""
print("---- script length:", len(js))
io.open(r"E:\MiniMax_Desktop\Work01\Taipei Travel\data\_check.js", "w", encoding="utf-8").write(js)
