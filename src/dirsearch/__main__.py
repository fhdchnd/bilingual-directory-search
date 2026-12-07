"""Command line: python -m dirsearch search "國語 牙醫" | python -m dirsearch route "..." """
import argparse, json, sys
from datetime import datetime
from pathlib import Path
from . import load_listings, DirectoryIndex, Router, LeadRequest

DATA = Path(__file__).resolve().parents[2] / "data" / "listings.json"


def main(argv=None):
    p = argparse.ArgumentParser(prog="dirsearch")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("-k", type=int, default=5)
    r = sub.add_parser("route"); r.add_argument("text"); r.add_argument("--when", default="2026-12-08T10:30"); r.add_argument("--customer", default="c-demo")
    p.add_argument("--data", default=str(DATA))
    a = p.parse_args(argv)
    listings = load_listings(a.data)
    if a.cmd == "search":
        for h in DirectoryIndex(listings).search(a.query, a.k):
            name = h.listing.names.get("zh_hant") or h.listing.names.get("en")
            tag = "  [sponsored]" if h.sponsored_label else ""
            print(f"{h.score:7.3f}  {h.listing.id}  {name} / {h.listing.names.get('en','')}{tag}")
    else:
        d = Router(listings).route(LeadRequest(a.customer, a.text, datetime.fromisoformat(a.when)))
        print(json.dumps({"status": d.status, "message": d.message, "targets": [t.__dict__ for t in d.targets],
                          "understood": {k: sorted(v) for k, v in d.understood.items()}}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.exit(main())
