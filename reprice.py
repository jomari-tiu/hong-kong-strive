"""Re-prices the Strive catalog in pesos (PHP). Safe to re-run."""
from api import gql, check

# handle: (price, compare_at or None). Wide boards (size ending in W) add WIDE_EXTRA.
PRICES = {
    "corduroy-cruiser": (28900, None),
    "kowloon-park": (24900, 27900),
    "lantau-line": (36900, None),
    "night-market": (26900, None),
    "typhoon-split": (38900, None),
    "first-chair": (21900, None),
    "anchor-binding": (14900, None),
    "tram-binding": (11900, 13900),
    "ridge-binding": (17900, None),
    "whiteout-shell-jacket": (21900, None),
    "groomer-bib": (16900, 19500),
    "lift-line-mitts": (3900, None),
    "corduroy-beanie": (1900, None),
    "harbour-gaiter": (1500, None),
}
WIDE_EXTRA = 1000

products = gql("""{ products(first: 100, query: "vendor:Strive") { nodes { id handle
  variants(first: 50) { nodes { id title } } } } }""")["products"]["nodes"]

MUTATION = """mutation($productId: ID!, $variants: [ProductVariantsBulkInput!]!) {
  productVariantsBulkUpdate(productId: $productId, variants: $variants) {
    productVariants { price } userErrors { field message } } }"""

for p in products:
    price, compare = PRICES[p["handle"]]
    variants = []
    for v in p["variants"]["nodes"]:
        extra = WIDE_EXTRA if v["title"].endswith("W") else 0
        variants.append({"id": v["id"], "price": f"{price + extra:.2f}",
                         "compareAtPrice": f"{compare + extra:.2f}" if compare else None})
    res = gql(MUTATION, {"productId": p["id"], "variants": variants}, mutation=True)
    if check(res, "productVariantsBulkUpdate"):
        print(f"  {p['handle']:24} ₱{price:,}" + (f"  (was ₱{compare:,})" if compare else ""))
