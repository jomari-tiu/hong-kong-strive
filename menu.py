"""Rebuilds the main menu with Shop / Ride dropdowns. Safe to re-run."""
from api import gql, check

MENU_ID = "gid://shopify/Menu/266797088991"
CONTACT_PAGE = "gid://shopify/Page/167057326303"

cols = {c["handle"]: c["id"] for c in gql("{ collections(first: 100) { nodes { id handle } } }")["collections"]["nodes"]}


def col(title, handle):
    return {"title": title, "type": "COLLECTION", "resourceId": cols[handle], "items": []}


items = [
    {"title": "Home", "type": "FRONTPAGE", "url": "/", "items": []},
    {"title": "Shop", "type": "CATALOG", "url": "/collections/all", "items": [
        col("Snowboards", "snowboards"),
        col("Bindings", "bindings"),
        col("Outerwear", "outerwear"),
        col("Accessories", "accessories"),
        col("New arrivals", "new-arrivals"),
    ]},
    {"title": "Ride", "type": "COLLECTION", "resourceId": cols["strive-house"], "items": [
        col("Park", "park"),
        col("Powder & Backcountry", "powder-backcountry"),
        col("Beginner friendly", "beginner-friendly"),
    ]},
    col("Sale", "sale"),
    {"title": "Contact", "type": "PAGE", "resourceId": CONTACT_PAGE, "items": []},
]

res = gql("""mutation($id: ID!, $title: String!, $handle: String!, $items: [MenuItemUpdateInput!]!) {
  menuUpdate(id: $id, title: $title, handle: $handle, items: $items) {
    menu { items { title url items { title url } } } userErrors { field message } } }""",
          {"id": MENU_ID, "title": "Main menu", "handle": "main-menu", "items": items}, mutation=True)
if check(res, "menuUpdate"):
    for i in res["menuUpdate"]["menu"]["items"]:
        print(f"{i['title']:10} {i['url']}")
        for c in i["items"]:
            print(f"   - {c['title']:22} {c['url']}")
