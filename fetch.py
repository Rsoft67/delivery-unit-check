"""Download public IC50 measurements from the ChEMBL API, one CSV per target."""
import csv, json, sys, time, urllib.request

API = "https://www.ebi.ac.uk"
FIELDS = ["molecule_chembl_id", "document_chembl_id", "assay_chembl_id",
          "standard_relation", "standard_value", "standard_units",
          "units", "value", "data_validity_comment", "potential_duplicate"]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "delivery-unit-check/1.0"})
    for wait in (20, 60, 120):
        try:
            return json.load(urllib.request.urlopen(req, timeout=180))
        except Exception as error:
            print("retry:", error, flush=True)
            time.sleep(wait)
    raise SystemExit("ChEMBL did not answer")


def fetch(target):
    url = (f"/chembl/api/data/activity.json?target_chembl_id={target}"
           f"&standard_type=IC50&limit=1000&only={','.join(FIELDS)}")
    with open(f"{target}.csv", "w", newline="", encoding="utf-8") as f:
        out = csv.DictWriter(f, FIELDS)
        out.writeheader()
        while url:
            page = get(API + url)
            out.writerows({k: row.get(k) for k in FIELDS} for row in page["activities"])
            meta = page["page_meta"]
            print(target, meta["offset"] + len(page["activities"]), "/", meta["total_count"], flush=True)
            url = meta["next"]
            time.sleep(10)


for target in sys.argv[1:]:
    fetch(target)
