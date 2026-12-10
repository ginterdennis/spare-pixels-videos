"""Country outlines for the maps (Natural Earth 1:110m admin-0, public domain; the copy that ships inside the
geopandas 0.14.4 wheel as datasets/naturalearth_lowres). Writes geo.json: {name: [[(lon360, lat), ...], ...]}
for the rings that fall inside the Pacific/Americas view (lon 90E..20W)."""
import json, os, sys
import shapefile   # pyshp

src = sys.argv[1]      # .../naturalearth_lowres/naturalearth_lowres.shp
r = shapefile.Reader(src)
fields = [f[0] for f in r.fields[1:]]
out = {}
for rec, shp in zip(r.records(), r.shapes()):
    name = rec[fields.index("name")]
    parts = list(shp.parts) + [len(shp.points)]
    for i in range(len(parts) - 1):
        ring = shp.points[parts[i]:parts[i + 1]]
        ring360 = [((lon + 360) % 360, lat) for lon, lat in ring]
        xs = [p[0] for p in ring360]
        if max(xs) - min(xs) > 180 or min(xs) < 90 or max(xs) > 340:
            continue
        out.setdefault(name, []).append([(round(x, 3), round(y, 3)) for x, y in ring360])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "geo.json"), "w"))
print(len(out), "countries;", sorted(out)[:80])
