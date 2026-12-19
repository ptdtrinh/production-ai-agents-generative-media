import csv

src = "examples/mediafactory/data/kids.csv"
dst = "examples/mediafactory/data/kids_hw3.csv"

with open(src, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

for r in rows:
    gift = r["wishlist"].split(",")[0].strip()   # first item on the list
    r["wish"] = f"{r['name']} wishes for {gift}"
    r["greeting"] = f"Dear {r['name']}, {gift} is on its way to you. Have a wonderful adventure!"
    r["prompt"] = (
        f"Children's storybook illustration, soft watercolor style, "
        f"a happy {r['age']}-year-old child playing with {gift} in a cozy room, "
        f"warm light, no text, no letters, no logos"
    )

with open(dst, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

print(len(rows), "rows written to", dst)
