"""L3 OpenAlex Q1 çekimi (03_CORPUS_PLAN §6.5; tarih 10 Aralık 2026).

Sürüm 4: §6.5'teki Q1, search.title_abstract_keywords, per_page=100 ve tarih
filtresi korunur. Anahtarsız basic sayfalama 10.000 kayda kadar çalışır;
ön kayıtlı cursor yönteminden sapma çekim günlüğünde belgelenir.

Kullanım: python code/l3_pull_openalex.py --out corpus/L3_pull --date 2026-12-10 --paging basic
Cursor modu için OPENALEX_API_KEY ortam değişkeni gerekir. Anahtar URL'ye,
ham dosyaya veya günlüğe yazılmaz. Önceki yarım dosya korunur.
Ham API yanıtları JSONL satırları olarak değiştirilmeden arşivlenir."""
import argparse, json, os, sys, time, urllib.parse, urllib.request, urllib.error, datetime, pathlib

Q1 = ('"hidden attractor" OR "hidden attractors" OR "hidden chaotic attractor" OR "hidden chaotic attractors" '
      'OR "hidden oscillation" OR "hidden oscillations" OR "hidden chaos" OR "hidden transient chaos" '
      'OR "coexisting hidden attractor" OR "coexisting hidden attractors" '
      'OR "co-existing hidden attractor" OR "co-existing hidden attractors"')
FILTER = "from_publication_date:2020-01-01,to_publication_date:2026-12-31"
PER_PAGE = "100"
SLEEP_S = 0.6


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--date", required=True)
    ap.add_argument("--paging", choices=("cursor", "basic"), default="cursor")
    a = ap.parse_args()

    key = os.environ.get("OPENALEX_API_KEY", "").strip()
    if a.paging == "cursor" and not key:
        sys.exit("OPENALEX_API_KEY ortam değişkeni boş. Anahtar: https://openalex.org/settings/api-key")

    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    raw = out / f"raw_{a.date}.jsonl"
    log = out / "pull_log.md"
    notes = []

    if raw.exists():
        n = 1
        while (out / f"raw_{a.date}_attempt{n}_incomplete.jsonl").exists():
            n += 1
        aside = out / f"raw_{a.date}_attempt{n}_incomplete.jsonl"
        raw.rename(aside)
        notes.append(f"- Önceki yarım deneme korundu: `{aside.name}` (yeniden adlandırıldı, içeriği değiştirilmedi)")

    cursor, page_number, n_pages, n_rec, total = "*", 1, 0, 0, None
    ids = set()
    started, error = now(), None
    headers = {"User-Agent": "ha-review-l3-pull/4"}
    if key and a.paging == "cursor":
        headers["Authorization"] = f"Bearer {key}"
    try:
        with raw.open("w", encoding="utf-8") as f:
            while True:
                params = {"search.title_abstract_keywords": Q1, "filter": FILTER,
                          "per_page": PER_PAGE}
                if a.paging == "cursor":
                    params["cursor"] = cursor
                else:
                    params["page"] = str(page_number)
                url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=60) as r:
                    body = r.read().decode("utf-8")
                    page = json.loads(body)
                count = page["meta"]["count"]
                if total is not None and count != total:
                    raise ValueError(f"meta.count changed between pages: {total} -> {count}")
                total = count
                if a.paging == "basic" and total > 10000:
                    raise ValueError("basic paging exceeds OpenAlex 10,000-record limit")
                res = page.get("results", [])
                if not res:
                    raise ValueError(f"empty page before expected total {total}")
                page_ids = [work["id"] for work in res]
                if len(page_ids) != len(set(page_ids)) or ids.intersection(page_ids):
                    raise ValueError(f"duplicate OpenAlex ID on page {page_number}")
                ids.update(page_ids)
                f.write(body + "\n")
                f.flush()
                n_rec += len(res)
                n_pages += 1
                if n_rec >= total:
                    break
                if a.paging == "cursor":
                    cursor = page["meta"].get("next_cursor")
                    if not cursor:
                        raise ValueError("next_cursor missing before total reached")
                else:
                    page_number += 1
                time.sleep(SLEEP_S)
    except urllib.error.HTTPError as e:
        error = f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}"
    except Exception as e:  # ağ hatası vb.
        error = f"{type(e).__name__}: {e}"

    ended = now()
    complete = error is None and total is not None and n_rec == total and len(ids) == total
    with log.open("a", encoding="utf-8") as g:
        g.write(f"\n## Çekim {a.date} (betik sürüm 4, {a.paging} sayfalama)\n"
                f"- Başlangıç (UTC): {started}\n- Bitiş (UTC): {ended}\n"
                f"- meta.count: {total}\n- Sayfa: {n_pages} (per-page {PER_PAGE})\n- Kayıt: {n_rec}\n"
                f"- Tekil OpenAlex ID: {len(ids)}\n"
                f"- Durum: {'TAMAM' if complete else 'EKSİK — ' + (error or 'kayıt sayısı meta.count ile uyuşmuyor')}\n"
                f"- Ham dosya: `{raw.name}`\n- Q1 alanı: `search.title_abstract_keywords`\n"
                f"- Q1 dizgesi: `{Q1}`\n- Filtre: `{FILTER}`\n"
                f"- Yöntem: basic modunda ön kayıtlı cursor yerine sayfa numarası kullanıldı; Q1, tarih filtresi ve örnekleme tohumu değişmedi.\n"
                + "".join(x + "\n" for x in notes))
    print(n_rec, "kayıt /", total, "meta.count;", raw, "| durum:", "TAMAM" if complete else "EKSİK")
    if not complete:
        sys.exit(1)


if __name__ == "__main__":
    main()
