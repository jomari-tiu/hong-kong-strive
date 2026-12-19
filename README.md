# Strive demo catalog

Not a theme branch. Holds the product import for the Hong Kong Strive dev store.

- `generate.py` builds `svg/` and `products.csv`
- `render.sh` renders `svg/` to `images/` with headless Chrome
- `products.csv` is imported in Shopify admin: Products → Import

`products.csv` points its image URLs at `images/` on this branch (raw.githubusercontent.com), so the branch must be pushed before importing.
