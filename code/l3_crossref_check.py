"""L3 DOI teyidi — Crossref. Örneklem (50) + yedek listenin ilk N kaydı.
Kullanım (proje kökünden): python code/l3_crossref_check.py --reserve 40
Çıktı: corpus/L3_pull/doi_check.csv (doi, crossref_title, crossref_journal, crossref_year, title_match, status).
Ağ erişimi gerekir; kişisel e-posta yazmayın."""
import argparse, csv, json, re, time, urllib.parse, urllib.request, urllib.error, difflib

def norm(s): return re.sub(r"[^a-z0-9]", "", (s or "").lower())

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--reserve", type=int, default=40); a = ap.parse_args()
    rows = list(csv.DictReader(open("corpus/L3_pull/sample_L3.csv", encoding="utf-8")))
    rows += list(csv.DictReader(open("corpus/L3_pull/sample_L3_reserve.csv", encoding="utf-8")))[: a.reserve]
    out = []
    for r in rows:
        doi = r["doi"].strip()
        rec = dict(order=r["order"], openalex_id=r["openalex_id"], doi=doi, openalex_title=r["title"])
        try:
            url = "https://api.crossref.org/works/" + urllib.parse.quote(doi)
            req = urllib.request.Request(url, headers={"User-Agent": "ha-review-l3-doicheck/1"})
            with urllib.request.urlopen(req, timeout=30) as f:
                m = json.loads(f.read().decode("utf-8"))["message"]
            ct = (m.get("title") or [""])[0]
            yr = (m.get("issued", {}).get("date-parts") or [[None]])[0][0]
            ratio = difflib.SequenceMatcher(None, norm(ct), norm(r["title"])).ratio()
            rec.update(crossref_title=ct, crossref_journal=(m.get("container-title") or [""])[0],
                       crossref_year=yr, crossref_type=m.get("type"), title_match=f"{ratio:.2f}",
                       status="OK" if ratio >= 0.85 else "BAŞLIK FARKLI — kontrol")
        except urllib.error.HTTPError as e:
            rec.update(status=f"HTTP {e.code}")
        except Exception as e:
            rec.update(status=f"HATA {type(e).__name__}")
        out.append(rec); time.sleep(0.3)
    cols = ["order","openalex_id","doi","openalex_title","crossref_title","crossref_journal","crossref_year","crossref_type","title_match","status"]
    with open("corpus/L3_pull/doi_check.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(out)
    ok = sum(1 for x in out if x["status"] == "OK")
    print(f"{ok}/{len(out)} OK; ayrıntı corpus/L3_pull/doi_check.csv")

if __name__ == "__main__":
    main()
