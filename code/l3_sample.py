"""L3 rastgele örneklem — sabit tohum 20270115 (corpus/L3_pull/README.md). Uygunluk elemesinden sonra çalıştırılır.
Kullanım: python l3_sample.py corpus/L3_pull/eligibility.csv corpus/L3_pull/sample_L3.csv"""
import csv, random, sys

SEED, N = 20270115, 50

def main(src, dst):
    rows = [r for r in csv.DictReader(open(src, encoding="utf-8")) if r["eligible"].strip().lower() == "yes"]
    rows.sort(key=lambda r: r["openalex_id"])
    pick = rows if len(rows) <= N else random.Random(SEED).sample(rows, N)
    with open(dst, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["order", "card_id"] + list(rows[0].keys()))
        w.writeheader()
        for i, r in enumerate(pick, 1):
            w.writerow({"order": i, "card_id": f"L3-XX-{i:03d}", **r})
    # Yedek sırası (10 Ara 2026 kararı, corpus/L3_pull/README.md): aynı tohumla tam permütasyon.
    # n <= 277 iken ilk 50'si yukarıdaki seçimle birebir aynıdır; bu kontrol edilir.
    perm = random.Random(SEED).sample(rows, len(rows))
    assert [r["openalex_id"] for r in perm[:len(pick)]] == [r["openalex_id"] for r in pick] or len(rows) <= N
    res = dst.replace(".csv", "_reserve.csv")
    with open(res, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["order"] + list(rows[0].keys()))
        w.writeheader()
        for i, r in enumerate(perm[len(pick):], len(pick) + 1):
            w.writerow({"order": i, **r})
    print(f"uygun: {len(rows)}, seçilen: {len(pick)}, yedek: {len(perm) - len(pick)}, tohum: {SEED}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
