"""Creates the custom.complete_the_setup metafield (list of products) and fills it for the boards.

Merchants edit these picks per product in admin (Products -> a board -> Metafields -> Complete the setup).
Safe to re-run.
"""
import json

from api import gql, check

DEFINITION = """mutation($d: MetafieldDefinitionInput!) {
  metafieldDefinitionCreate(definition: $d) { createdDefinition { id } userErrors { field message code } } }"""

res = gql(DEFINITION, {"d": {
    "name": "Complete the setup",
    "namespace": "custom",
    "key": "complete_the_setup",
    "description": "Gear that goes with this product. Shown under the buy buttons with quick add.",
    "type": "list.product_reference",
    "ownerType": "PRODUCT",
    "access": {"storefront": "PUBLIC_READ"},
}}, mutation=True)
errs = res["metafieldDefinitionCreate"]["userErrors"]
print("definition:", "created" if not errs else errs[0]["message"])

# Board -> the binding that suits its riding style, then outerwear/accessories
PICKS = {
    "corduroy-cruiser": ["anchor-binding", "groomer-bib", "corduroy-beanie"],
    "first-chair": ["anchor-binding", "lift-line-mitts", "corduroy-beanie"],
    "kowloon-park": ["tram-binding", "lift-line-mitts", "corduroy-beanie"],
    "night-market": ["tram-binding", "whiteout-shell-jacket", "harbour-gaiter"],
    "lantau-line": ["ridge-binding", "whiteout-shell-jacket", "harbour-gaiter"],
    "typhoon-split": ["ridge-binding", "whiteout-shell-jacket", "lift-line-mitts"],
}

ids = {p["handle"]: p["id"] for p in gql('{ products(first: 100, query: "vendor:Strive") { nodes { id handle } } }')
       ["products"]["nodes"]}

metafields = [{
    "ownerId": ids[board], "namespace": "custom", "key": "complete_the_setup",
    "type": "list.product_reference", "value": json.dumps([ids[h] for h in picks]),
} for board, picks in PICKS.items()]

res = gql("""mutation($m: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $m) { metafields { owner { ... on Product { handle } } } userErrors { field message } } }""",
          {"m": metafields}, mutation=True)
if check(res, "metafieldsSet"):
    print("picks set on:", ", ".join(m["owner"]["handle"] for m in res["metafieldsSet"]["metafields"]))
