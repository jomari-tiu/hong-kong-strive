"""Admin API helper: runs GraphQL through `shopify store execute`."""

import json
import os
import subprocess
import sys
import tempfile
import uuid

STORE = "hong-kong-strive.myshopify.com"
LOCATION = "gid://shopify/Location/94164156639"  # Shop location
ONLINE_STORE = "gid://shopify/Publication/245342699743"
IMG = "https://raw.githubusercontent.com/jomari-tiu/hong-kong-strive/catalog-data/images/"
SHOPIFY = "shopify.cmd" if os.name == "nt" else "shopify"


def gql(query, variables=None, mutation=False):
    with tempfile.TemporaryDirectory() as d:
        qf, vf, of = (os.path.join(d, n) for n in ("q.graphql", "v.json", "o.json"))
        open(qf, "w", encoding="utf-8").write(query)
        cmd = [SHOPIFY, "store", "execute", "-s", STORE, "--no-input", "-j",
               "--query-file", qf, "--output-file", of]
        if variables is not None:
            open(vf, "w", encoding="utf-8").write(json.dumps(variables))
            cmd += ["--variable-file", vf]
        if mutation:
            cmd.append("--allow-mutations")
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        if not os.path.exists(of):
            sys.exit(f"GraphQL call failed:\n{r.stdout}\n{r.stderr}")
        out = json.load(open(of, encoding="utf-8"))
    out = out.get("data", out)
    return out


def check(result, key):
    errs = result[key].get("userErrors") or []
    if errs:
        print(f"  ! {key}: {errs}")
    return not errs


