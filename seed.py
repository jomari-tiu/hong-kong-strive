"""Seeds Hong Kong Strive through the Admin API (via `shopify store execute`).

1. Creates the 3 boards the CSV import skipped (multi-value terrain).
2. Sets stock on every Strive variant at Shop location.
3. Creates automated collections and publishes them to the Online Store.

Safe to re-run: existing products/collections are skipped, stock is set (not added).
"""
import json
import uuid

from api import gql, check, LOCATION, ONLINE_STORE, IMG

# ------------------------------------------------------------ 1. missing boards

MISSING = [
    dict(handle="corduroy-cruiser", title="Corduroy Cruiser", tags=["Snowboards", "All-mountain", "Park", "Strive house"],
         body="<p>Named after the first groomer of the morning. A directional twin that rolls tidy, "
              "carves clean on hardpack and still pops off a side hit when the run gets boring.</p>"
              "<ul><li>Poplar core with carbon stringers</li><li>Hybrid camber</li><li>Sintered base</li></ul>",
         sizes=["150", "154", "157", "160W"], price=529, wide_extra=20, sku="STR-CRC",
         specs=dict(flex=5, shape="Directional Twin", terrain=["All-mountain", "Park"], level="Intermediate")),
    dict(handle="lantau-line", title="Lantau Line", tags=["Snowboards", "Powder", "Backcountry", "New"],
         body="<p>A stiff directional charger for the days you hike past the rope. Long nose, set-back stance "
              "and a tail that holds when it gets steep.</p>"
              "<ul><li>Full-length carbon laminates</li><li>Directional camber</li><li>Sintered 8000 base</li></ul>",
         sizes=["156", "160", "163"], price=649, sku="STR-LTL",
         specs=dict(flex=8, shape="Directional", terrain=["Powder", "Backcountry"], level="Advanced")),
    dict(handle="night-market", title="Night Market", tags=["Snowboards", "Park", "All-mountain", "New"],
         body="<p>Lights on, crowds gone. A mid-soft twin for laps under the floodlights, equally happy in "
              "the park or cruising back to the lift.</p>"
              "<ul><li>Poplar core</li><li>Hybrid rocker</li><li>Glow-in-the-dark sidewalls</li></ul>",
         sizes=["147", "151", "154"], price=489, sku="STR-NMK",
         specs=dict(flex=4, shape="Twin", terrain=["Park", "All-mountain"], level="Intermediate")),
]

PRODUCT_SET = """
mutation($input: ProductSetInput!) {
  productSet(synchronous: true, input: $input) {
    product { id handle }
    userErrors { field message }
  }
}"""

existing = {p["handle"] for p in gql('{ products(first: 100, query: "vendor:Strive") { nodes { handle } } }')
            ["products"]["nodes"]}

print("1. Missing boards")
for b in MISSING:
    if b["handle"] in existing:
        print(f"  = {b['handle']} already exists")
        continue
    s = b["specs"]
    variants = []
    for size in b["sizes"]:
        price = b["price"] + (b.get("wide_extra", 0) if size.endswith("W") else 0)
        variants.append({
            "optionValues": [{"optionName": "Size", "name": size}],
            "price": f"{price:.2f}",
            "sku": f"{b['sku']}-{size}",
            "inventoryPolicy": "DENY",
            "inventoryItem": {"tracked": True, "measurement": {"weight": {"value": 3.2, "unit": "KILOGRAMS"}}},
            "inventoryQuantities": [{"locationId": LOCATION, "name": "available", "quantity": 0}],
        })
    product_input = {
        "title": b["title"], "handle": b["handle"], "descriptionHtml": b["body"], "vendor": "Strive",
        "productType": "Snowboard", "tags": b["tags"], "status": "ACTIVE",
        "productOptions": [{"name": "Size", "values": [{"name": v} for v in b["sizes"]]}],
        "variants": variants,
        "files": [{"originalSource": f"{IMG}{b['handle']}-{n}.png", "alt": b["title"], "contentType": "IMAGE"}
                  for n in (1, 2)],
        "metafields": [
            {"namespace": "custom", "key": "flex", "type": "number_integer", "value": str(s["flex"])},
            {"namespace": "custom", "key": "shape", "type": "single_line_text_field", "value": s["shape"]},
            {"namespace": "custom", "key": "terrain", "type": "list.single_line_text_field",
             "value": json.dumps(s["terrain"])},
            {"namespace": "custom", "key": "rider_level", "type": "single_line_text_field", "value": s["level"]},
        ],
    }
    res = gql(PRODUCT_SET, {"input": product_input}, mutation=True)
    if check(res, "productSet"):
        pid = res["productSet"]["product"]["id"]
        pub = gql("""mutation($id: ID!, $input: [PublicationInput!]!) {
                       publishablePublish(id: $id, input: $input) { userErrors { field message } } }""",
                  {"id": pid, "input": [{"publicationId": ONLINE_STORE}]}, mutation=True)
        check(pub, "publishablePublish")
        print(f"  + {b['handle']}")

# ------------------------------------------------------------ 2. stock

# Per-product stock by option-1 position. Middle sizes carry the most, edges the least.
# A few deliberate low-stock (1-2) and sold-out (0) cases for testing the theme.
STOCK = {
    "corduroy-cruiser": [6, 14, 11, 3],
    "kowloon-park": [9, 16, 7],
    "lantau-line": [4, 6, 2],
    "night-market": [0, 12, 8],            # 147 sold out (on purpose)
    "typhoon-split": [2, 5],               # low stock
    "first-chair": [10, 18, 15, 6],
    "anchor-binding": {"S": 6, "M": 14, "L": 9},
    "tram-binding": {"S": 5, "M": 11, "L": 4},
    "ridge-binding": {"S": 3, "M": 7, "L": 1},   # L: last one
    "whiteout-shell-jacket": {"XS": 3, "S": 8, "M": 12, "L": 10, "XL": 4},
    "groomer-bib": {"S": 6, "M": 10, "L": 9, "XL": 2},
    "lift-line-mitts": {"S": 12, "M": 20, "L": 14},
    "corduroy-beanie": {"Lime": 30, "Orange": 24, "Bone": 0},  # Bone sold out (on purpose)
    "harbour-gaiter": {"Default Title": 40},
}
COLOR_TRIM = {"Sand": -2, "Pine": -1, "Bone": -1, "Lime": 1}  # vary colours a little

products = gql("""{ products(first: 100, query: "vendor:Strive") { nodes { handle
  variants(first: 50) { nodes { title selectedOptions { value } inventoryItem { id } } } } } }""")["products"]["nodes"]

quantities = []
for p in products:
    plan = STOCK.get(p["handle"])
    if plan is None:
        continue
    for i, v in enumerate(p["variants"]["nodes"]):
        opts = [o["value"] for o in v["selectedOptions"]]
        if isinstance(plan, list):
            qty = plan[i]
        else:
            qty = plan.get(opts[0], 5)
            if len(opts) > 1 and qty > 0:
                qty = max(1, qty + COLOR_TRIM.get(opts[1], 0))
        quantities.append({"inventoryItemId": v["inventoryItem"]["id"], "locationId": LOCATION, "quantity": qty,
                           "changeFromQuantity": None})

print(f"2. Stock: setting {len(quantities)} variants")
for start in range(0, len(quantities), 100):
    res = gql(("""mutation($input: InventorySetQuantitiesInput!) {
                   inventorySetQuantities(input: $input) @idempotent(key: "KEY") { userErrors { field message } } }""").replace("KEY", str(uuid.uuid4())),
              {"input": {"name": "available", "reason": "correction",
                         "quantities": quantities[start:start + 100]}}, mutation=True)
    check(res, "inventorySetQuantities")
print(f"  total units: {sum(q['quantity'] for q in quantities)}")

# ------------------------------------------------------------ 3. collections

def rule(column, relation, condition):
    return {"column": column, "relation": relation, "condition": condition}


COLLECTIONS = [
    ("Snowboards", "snowboards", "Boards for every line, from first turns to storm days.",
     False, [rule("TYPE", "EQUALS", "Snowboard")]),
    ("Bindings", "bindings", "Soft for the park, stiff for speed.",
     False, [rule("TYPE", "EQUALS", "Bindings")]),
    ("Outerwear", "outerwear", "Shells and bibs for long days on the hill.",
     False, [rule("TYPE", "EQUALS", "Outerwear")]),
    ("Accessories", "accessories", "Mitts, beanies and the small things that make a cold chair bearable.",
     False, [rule("TYPE", "EQUALS", "Accessories")]),
    ("Sale", "sale", "Last season's favourites, marked down.",
     False, [rule("IS_PRICE_REDUCED", "IS_SET", "")]),
    ("New arrivals", "new-arrivals", "Fresh off the press this season.",
     False, [rule("TAG", "EQUALS", "New")]),
    ("Park", "park", "Soft flex, true twins, rail-ready.",
     False, [rule("TAG", "EQUALS", "Park")]),
    ("Powder & Backcountry", "powder-backcountry", "For the days you hike past the rope.",
     True, [rule("TAG", "EQUALS", "Powder"), rule("TAG", "EQUALS", "Backcountry")]),
    ("Beginner friendly", "beginner-friendly", "Forgiving gear for your first season.",
     False, [rule("TAG", "EQUALS", "Beginner")]),
    ("Strive house", "strive-house", "Everything we design and make ourselves.",
     False, [rule("VENDOR", "EQUALS", "Strive")]),
]

have = {c["handle"] for c in gql("{ collections(first: 100) { nodes { handle } } }")["collections"]["nodes"]}

print("3. Collections")
for title, handle, desc, disjunctive, rules in COLLECTIONS:
    if handle in have:
        print(f"  = {handle} already exists")
        continue
    res = gql("""mutation($input: CollectionInput!) {
                   collectionCreate(input: $input) { collection { id } userErrors { field message } } }""",
              {"input": {"title": title, "handle": handle, "descriptionHtml": f"<p>{desc}</p>",
                         "sortOrder": "BEST_SELLING",
                         "ruleSet": {"appliedDisjunctively": disjunctive, "rules": rules}}}, mutation=True)
    if not check(res, "collectionCreate"):
        continue
    cid = res["collectionCreate"]["collection"]["id"]
    pub = gql("""mutation($id: ID!, $input: [PublicationInput!]!) {
                   publishablePublish(id: $id, input: $input) { userErrors { field message } } }""",
              {"id": cid, "input": [{"publicationId": ONLINE_STORE}]}, mutation=True)
    check(pub, "publishablePublish")
    print(f"  + {handle}")

print("Done.")
