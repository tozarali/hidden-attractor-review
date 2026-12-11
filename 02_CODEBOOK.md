# 02_CODEBOOK — Kod kitabı — kart şeması, sınıflar, K kodları, hüküm sözlüğü

> Bu dosya birleştirilmiş bir bağlam dosyasıdır. Bölüm numaraları (§) korunmuştur; çapraz atıflar `DOSYA §n.m` biçimindedir.


---

# §7 — Card System (kart şeması)

> Kart **taslaklarını** VS Code'da Claude Code çıkarır (`literatur/CLAUDE_CODE_CARD_PROMPT.md`; kurallar `CARD_EXTRACTOR_INSTRUCTIONS.md`); her kartı kullanıcı tam metne karşı doğrular (`verified`). Ana proje kartları okur, denetler, sentezler; kart üretmez. Bu dosya şemanın tek doğruluk kaynağıdır; kart çıkarıcı talimatı bu dosyayla birebir uyumlu olmalıdır.

## 7.1 İlke [KARAR]
- **Bir kaynak = bir kart = JSONL dosyasında bir satır.**
- Kartlar makalenin tek atıf kaynağıdır: kartı olmayan kaynak metne girmez; `verified=false` kart metinde kullanılmaz.
- Gizli/öz-uyarılmış çekici **iddiası taşıyan** kaynaklarda kartın içine bir veya birden fazla **iddia bloğu** (`claims[]`) eklenir. İddia taşımayan kaynaklarda (kuram, yöntem, kitap) `claims` boş liste olur.
- Alan adları İngilizce; `key_claim`, `review_relevance` İngilizce (makaleye taşınabilsin); `notes_tr` Türkçe.
- Alıntı en fazla 1 tane, 15 kelimenin altında, sayfa numarasıyla.
- Yayımlanan iddia (kaynak ne dedi), kaynağın sunduğu kanıt (neyle destekledi) ve değerlendirme (biz ne diyoruz) **ayrı alanlarda** tutulur; asla karıştırılmaz.

## 7.2 Kart kimliği
`{katman}-{sınıf}-{3 hane}` → ör. `L1-H3-004`, `L2-H2-017`, `L3-XX-031` (L3'te sınıf kartlama sırasında atanır).
`citekey`: `soyadYılİlkKelime` (ör. `dong2022dynamic`).

## 7.3 Ana kart alanları
| Alan | Tür | Zorunlu | Açıklama / izinli değerler |
|---|---|---|---|
| `card_id` | str | ✔ | §7.2 |
| `citekey` | str | ✔ | |
| `layers` | list[enum] | ✔ | `L1_backbone` / `L2_snowball` / `L3_recent` — bir kaynak birden fazla katmanda olabilir (tek kart) |
| `discovery_routes` | list[str] | ✔ | Tüm keşif yolları, ör. `["backbone", "forward:L1-H0-002", "openalex_Q1_2027-01-15"]` |
| `l3_sampled` | bool | ✔ | Kaynak `sample_L3.csv`'deki rastgele 50'de mi? (T3–T4 paydası buna bağlı) |
| `authors` | list[str] | ✔ | "Soyad, A." |
| `year` | int | ✔ | |
| `title` | str | ✔ | |
| `venue` | str | ✔ | |
| `volume_pages` | str | | |
| `doi_or_url` | str | ✔ | |
| `source_type` | enum | ✔ | `research` / `review` / `book` / `chapter` / `thesis` / `preprint` / `comment` / `conference` |
| `peer_reviewed` | bool | ✔ | |
| `h_class` | list[enum] | ✔ | `H0`–`H7` (`03_CORPUS_PLAN` §6.3) |
| `concepts` | list[enum] | ✔ | `K01`–`K15` (`02_CODEBOOK` §8.4) |
| `components` | list[enum] | ✔ | `attraction` / `chaos` / `hiddenness` / `novelty` / `physical` / `definition` / `method` |
| `system_names` | list[str] | | ör. `["Chua"]`, `["Yang–Chen (shifted)"]` |
| `evidence_level` | enum | ✔ | Kaynağın kendi ana iddiası için: `proved` / `measured` / `only_drawn` / `not_applicable` (tanım, yöntem derlemesi) |
| `key_claim` | str | ✔ | 1–2 cümle, İngilizce parafraz; kaynağın gerçekten söylediği |
| `review_relevance` | str | ✔ | Review için anlamı, 1 cümle, İngilizce |
| `quote` | str | | ≤ 15 kelime + sayfa |
| `box_candidate` | enum | ✔ | `none` / `A_dong` / `B_lorenz` / `C_rf` / `D_chua` / `other_negative` / `other_positive` |
| `section_target` | list[str] | ✔ | makale bölüm numaraları (`04_PAPER_PLAN` §14.1) |
| `priority` | enum | ✔ | `A` / `B` / `C` |
| `competitor_flag` | bool | ✔ | Rakip review mi? (Guan–Xie: true) |
| `relevance_score` | int 0–3 | ✔ | 3 = tezin taşıyıcısı |
| `claims` | list[obj] | ✔ | §7.4; iddia yoksa `[]` |
| `verified` | bool | ✔ | Tam metin okundu ve kart tam metne karşı kontrol edildi mi? |
| `status` | enum | ✔ | `carded` / `verified` / `used` / `locked` |
| `notes_tr` | str | | Türkçe notlar |
| `date_added` | str | ✔ | YYYY-MM-DD |
| `coding` | obj | ✔ | Kartın tamamı için: `{"codebook_version": "1.2", "coder": "draft-claude" veya baş harfler, "date": "YYYY-MM-DD", "confidence": "high/medium/low"}`. `claims[].coding` blok düzeyinde ayrıca kalır. (v1.1) |

## 7.4 İddia bloğu (`claims[]` — her öğe bir iddia)
Birim: **sistem × açıkça ayırt edilebilir parametre rejimi × iddia**. Aynı iddiayı tekrarlayan paneller yeni blok açmaz.
**Katalog istisnası (v1.1, yalnızca L1 ve L2):** Çok sayıda sistemi tek tabloda sunan katalog makalelerinde (ör. Jafari–Sprott tipi listeler) katalog başına **tek özet blok** açılabilir; sistemler `system_names`'te listelenir, `notes_tr`'de "katalog: tek blok" yazılır. L1/L2 blokları T3/T4 paydasına girmediği için (§7.4b) bu sayımları etkilemez. **L3:** Sisteme ve rejime bağlanabilen her iddia ayrı blok; şekil zorunlu değildir. Kanıt sistemler arasında taşınmaz. Eşlenemeyen toplu iddia `notes_tr` ve S5’te ayrı kaydedilir; blok paydasına girmez. 047 Y1/Y2 için yazım planı §4.1.

| Alan | Tür | Açıklama |
|---|---|---|
| `claim_id` | str | `{citekey}-{sys}-{regime}-{n}` |
| `claim_origin` | enum | `original` (kaynak kendi sistemi için iddia ediyor) / `published_reassessment` (kaynak başka bir yayının iddiasını yeniden değerlendiriyor; `reassessed_source` alanına kart kimliği) |
| `claim_type` | enum | `hidden_chaotic` / `hidden_periodic` / `hidden_transient_chaos` / `hidden_sna` / `self_excited` / `no_equilibrium_chaos` / `coexisting_hidden` / `other` (v1.1: geçici kaos ve SNA eklendi) |
| `claim_locator` | str | sayfa / bölüm / denklem / şekil |
| `claim_verbatim` | str | Kaynağın özgün ifadesi, ≤ 15 kelime. L3 nihai doğrulamasında `claim_locator` ile birlikte doldurulur. |
| `named_hidden_by_author` | enum | `yes` / `no` / `unclear`. Nihai L3 doğrulamasında zorunlu. `yes`: yazar bu hedefi bu rejimde açıkça hidden olarak adlandırır, ifade ve konum kaydedilir. `no`: metin kontrol edildi, açık adlandırma yok. `unclear`: adlandırmanın hedef veya rejime ait olup olmadığı belirsiz. `claim_type`’tan türetilmez. Eski kartta eksik alan doğrulama bekliyor demektir. |
| `claim_prominence` | list | `title` / `abstract` / `conclusion` / `body_only` |
| `definition_used` | obj | `{"cited": "...", "variant": "LK_neighbourhood / informal / none", "stated": true/false, "equilibria_scope": "all / unstable / not_stated", "instability_criterion": "linear / lyapunov / not_stated / not_applicable", "neighbourhood": "open_neighbourhood / small_neighbourhood / fixed_radius / not_stated", "reading": "strict / computational / not_stated", "applied_as": "..."}` (v1.2: alt alanlar §8.7). `applied_as`: kaynağın tanımı uygulamada nasıl kullandığı, ≤ 25 kelime parafraz (ör. "kesitte denge çevresinde boş bölge"). |
| `system` | obj | `{"dimension": 3, "autonomous": true, "order": "integer", "regularity": "smooth/piecewise_smooth", "equations_locator": "...", "parameters": "...", "ics": "..."}` |
| `equilibrium_class` | enum | `none` / `isolated_all_stable` / `isolated_with_unstable` / `curve` / `surface` / `mixed` / `unknown` |
| `equilibria` | obj | `{"reported": [...], "reported_method": "analytic_full / analytic_partial / numerical / none", "checked_by_coder": true/false, "checked_result": "...", "missed": int or null, "missed_components": "..." }` |
| `evidence_attraction` | obj | `{"methods": [§8.7 sözlüğü], "methods_other": "serbest metin, yalnızca other varsa", "horizon": "...", "multiple_ics_on_set": true/false/null, "transient_discussed": true/false, "escape_test": true/false}` |
| `evidence_chaos` | obj | `{"methods": [§8.7 sözlüğü], "methods_other": "...", "le_values": "...", "window": "...", "solver": "...", "sensitivity_reported": true/false}` |
| `evidence_hiddenness` | obj | `{"methods": [§8.7 sözlüğü], "methods_other": "...", "basin_slice_plane": "...", "slice_contains_equilibria": "per-equilibrium list or null", "radii": "...", "directions": "...", "horizon": "..."}` |
| `novelty` | obj | `{"claimed_new": true/false, "nearest_known_cited": "...", "equivalence_checked_by_source": true/false}` |
| `reproducibility` | obj | `{"equations": bool, "parameters": bool, "ics": bool, "solver": bool, "tolerances": bool, "code": bool}` |
| `physical_evidence` | obj or null | `{"type": "circuit_sim / circuit_exp / mechanical_exp / none", "ic_control_described": bool}` |
| `assessment` | obj | §7.5 — **değerlendirme**; kaynak ne derse desin bizim hükmümüz |
| `reviewer_illustration` | obj or null | **Bu derlemenin kendi vaka hesabı** — `assessment`'tan ayrı: `{"findings": [{"what": "...", "level": "proved|illustrated", "scope": "..."}], "open": ["..."], "script": "..."}`. Yalnızca vaka kutularındaki kaynaklarda dolu; korpus tablolarına girmez. |
| `coding` | obj | `{"codebook_version": "1.2", "coder": "AT", "date": "...", "confidence": "high/medium/low"}` |

## 7.4b Tablo paydası kuralı [KARAR; 11 Aralık uygulama açıklaması]
- **T3 ve T4 (nicel korpus tabloları)** nihai L3 makale listesi (`corpus/L3_pull/L3_final_list.csv`) ile eşleşen ve doğrulama defteriyle teyit edilmiş bloklardan hesaplanır. `l3_sampled` listeden bağımsız dahil etme ölçütü değildir. Ana paydaya girecek blokta `claim_origin = original` olmalı ve sistem 3B, otonom, tam sayı mertebeli ve sürekli zamanlı olmalı.
- Birim: iddia bloğu; makale sayısı ayrıca verilir (bir makalede birden çok iddia olabilir).
- Omurga ve kartopu (L1, L2) iddiaları nicel paydaya girmez; sentezde betimsel olarak kullanılır (ayrı tablo/metin, "not part of the audited sample" notuyla).
- `published_reassessment` blokları paydaya girmez; Bölüm 5–6'da tarihçe/tuzak örneği olarak kullanılır.
- `assessment` hükümleri **yalnızca kaynağın kendi kanıtına** dayanır; `reviewer_illustration` hiçbir tabloda sayılmaz.
- **L3 analiz paydası [KARAR]:**
  - Örnekleme birimi **makale**, raporlama birimi **iddia bloğu**. T3/T4 her satırda iki sayıyı da verir: "n blok (m makale)".
  - Paydaya giren `claim_type`: `hidden_chaotic`, `coexisting_hidden`, `hidden_transient_chaos`, `hidden_sna`. `equilibrium_class = none` ise blok, yazarın etiketinden ve ilk `claim_type` kodundan bağımsız olarak dengesiz sistemler grubunda raporlanır; bu grup ana T3/T4 paydasının dışındadır. Özgün `no_equilibrium_chaos` blokları bu grupta gösterilir. F4’te kodlanmış gizli iddialar içindeki dengesiz bloklar görünür; `named_hidden_by_author` dağılımı ayrıca verilir. Kayda yazılan `claim_type` analitik gruplama için değiştirilmez.
  - Paydaya girmeyen: `hidden_periodic`, `self_excited`, `other`. Bunlar kartta kodlanır; sayıları tablo dipnotunda verilir. Bir makaleyi örnekleme sokan gizli kaotik çekici iddiasının yanındaki bu yardımcı iddialar paydaya girmez.
  - Q15 (denge sayımı) paydası: paydaya giren bloklardan denge listesi denetlenebilen (`equilibria.checked_by_coder = true`) olanlar; denetlenemeyen blok sayısı ayrıca verilir.

## 7.5 Değerlendirme alt-alanı (`assessment`)
```json
"assessment": {
  "attraction": {"level": "proved|measured|only_drawn|unassessable", "verdict": "...", "basis": ["..."]},
  "chaos":      {"level": "...", "verdict": "...", "basis": ["..."]},
  "hiddenness": {"level": "...", "verdict": "...", "basis": ["..."], "scope": {"equilibrium": null, "radii": null, "T": null, "directions": null, "solver": null, "target_set": null}},  // v1.2
  "equivalence": {"status": "not_checked|none_found|exact|partial", "transformation": null, "scope": null},
  "limitations": []
}
```
Hüküm sözlüğü (`verdict`) `02_CODEBOOK` §8.5'tedir. **Kural:** Değerlendirmeyi kullanıcı kodlar; varsayılan olarak yalnızca kaynağın kendi sunduğu kanıta göre kodlanır (yeniden hesap yapılmaz). Kendi hesabımız varsa `basis` içinde `"illustrated: ..."` önekiyle yazılır.

## 7.6 Kart yaşam döngüsü [KARAR]
`candidate` → `carded` (zorunlu alanlar dolu) → `verified` (tam metne karşı kontrol) → `used` (metinde atıf var) → `locked` (gönderim sürümü).
Gönderimden önce: `used` olup `verified=false` olan kart kalmaz.

## 7.7 Kalite kontrol listesi (her 25 kartta bir — bu projede "denetim" moduyla)
- [ ] `key_claim` kaynağın gerçekten söylediği şey mi (abartı yok)?
- [ ] `evidence_level` doğru mu (görsel = only_drawn, yöntemli sayısal = measured, teorem/doğrulanmış hesap = proved)?
- [ ] `claims[].assessment.*.verdict` ile `basis` tutarlı mı?
- [ ] `equilibrium_class` ile `equilibria.checked_result` tutarlı mı?
- [ ] Dengesiz sistemde `hiddenness.verdict = vacuous_no_equilibria` mı (başka hüküm değil)?
- [ ] Sonlu taramaya dayanan hükümde `scope` dolu mu?
- [ ] Tekrar eden DOI var mı?
- [ ] `section_target` dağılımı dengeli mi?

## 7.8 Kartlardan otomatik üretilecek çıktılar (bu projede "korpus tablosu" modu)
| Çıktı | Kullanım |
|---|---|
| Denge sınıfı × hiddenness verdict (sınıf bazlı paydalar) | T3 |
| Bileşen × kanıt düzeyi (attraction / chaos / hiddenness) | T4 |
| İddia yeri (`claim_prominence`) × kanıt düzeyi | T4 alt panel |
| Kanıt yöntemlerinin sıklığı (bileşen başına) | Şekil F3 |
| Yeniden üretilebilirlik skoru dağılımı | T4 ek / metin |
| Denge sayım yöntemi (`reported_method`) ve `missed` sıklığı | Bölüm 6 (K02) |
| Tanım varyantlarının sayımı (`definition_used`) | Bölüm 2 |
| Yıl × katman zaman çizelgesi | Şekil F2 |
| Bölüm başına kaynak sayısı | Yazım dengesi |

## 7.9 Örnek kart (L1, iddia bloğu olmayan; `[DOĞRULANACAK]` alanlar tam metinden doldurulacak)
```json
{"card_id":"L1-H0-001","citekey":"leonov2013hidden","layers":["L1_backbone"],"discovery_routes":["backbone"],"l3_sampled":false,"authors":["Leonov, G. A.","Kuznetsov, N. V."],"year":2013,"title":"Hidden attractors in dynamical systems. From hidden oscillations in Hilbert–Kolmogorov, Aizerman, and Kalman problems to hidden chaotic attractor in Chua circuits","venue":"International Journal of Bifurcation and Chaos","volume_pages":"23(1) 1330002","doi_or_url":"https://doi.org/10.1142/S0218127413300024","source_type":"review","peer_reviewed":true,"h_class":["H0","H4"],"concepts":["K01","K11","K12"],"components":["definition","hiddenness","physical"],"system_names":["Chua"],"evidence_level":"not_applicable","key_claim":"TO_FILL_FROM_FULL_TEXT","review_relevance":"Source of the standard self-excited/hidden distinction and of the positive-practice Chua case.","quote":"","box_candidate":"D_chua","section_target":["2","7"],"priority":"A","competitor_flag":false,"relevance_score":3,"claims":[],"verified":false,"status":"carded","notes_tr":"Tanımın tam ifadesi ve sayfa numarası alınacak.","date_added":"YYYY-MM-DD"}
```

## 7.10 Örnek iddia bloğu (Dong 2022) — kaynak değerlendirmesi (`assessment`) ile derleme vaka hesabı (`reviewer_illustration`) ayrı
Not: `assessment` yalnızca kaynağın kanıtına ve kodlayıcının denge kontrolüne dayanır → gizlilik `indeterminate`. Eyerin varlığı ve denklik **derlemenin** bulgusudur → `reviewer_illustration` (proved); eyerden erişim → `illustrated`, yalnızca d=10.
```json
{"claim_id":"dong2022dynamic-YCshift-d10-1","claim_origin":"original","claim_type":"hidden_chaotic","claim_locator":"Abstract; Sec. 3.4; Eq. 2","claim_verbatim":"","claim_prominence":["title","abstract"],"definition_used":{"cited":"TO_CHECK","variant":"TO_CHECK","stated":null},"system":{"dimension":3,"autonomous":true,"order":"integer","regularity":"smooth","equations_locator":"Eq. 2","parameters":"(a,b,c,d)=(35,3,35,10)","ics":"(1,1,1)"},"equilibrium_class":"isolated_with_unstable","equilibria":{"reported":["(±√(bc+d), ±√(bc+d), c)"],"reported_method":"analytic_partial","checked_by_coder":true,"checked_result":"E0=(0,0,-d/b) saddle (λ+≈23.09 at d=10); E1,2 stable foci","missed":1,"missed_components":null},"evidence_attraction":{"methods":["single_trajectory"],"horizon":"TO_CHECK","multiple_ics_on_set":null,"transient_discussed":false,"escape_test":false},"evidence_chaos":{"methods":["LE_TO_CHECK"],"le_values":"TO_CHECK","window":"","solver":"TO_CHECK","sensitivity_reported":null},"evidence_hiddenness":{"methods":["basin_slice"],"basin_slice_plane":"TO_CHECK","slice_contains_equilibria":"TO_CHECK","radii":null,"directions":null,"horizon":null},"novelty":{"claimed_new":true,"nearest_known_cited":"Yang–Chen","equivalence_checked_by_source":false},"reproducibility":{"equations":true,"parameters":true,"ics":true,"solver":"TO_CHECK","tolerances":"TO_CHECK","code":false},"physical_evidence":{"type":"circuit_TO_CHECK","ic_control_described":null},"assessment":{"attraction":{"level":"TO_CODE","verdict":"TO_CODE","basis":[]},"chaos":{"level":"TO_CODE","verdict":"TO_CODE","basis":[]},"hiddenness":{"level":"TO_CODE","verdict":"indeterminate","basis":["source rationale rests on two stable equilibria; equilibrium list is incomplete (coder check: missed saddle E0)"],"scope":null},"equivalence":{"status":"not_checked","transformation":null,"scope":null},"limitations":["Equilibrium list incomplete; original hiddenness rationale invalid."]},"reviewer_illustration":{"findings":[{"what":"missed saddle E0=(0,0,-d/b) exists for all d>-105","level":"proved","scope":"algebraic, all d"},{"what":"Z=z+d/b maps the flow exactly to Yang–Chen with c_eff=c+d/b (b≠0)","level":"proved","scope":"algebraic, all d"},{"what":"orbits started on the unstable eigendirection of E0 at r=1e-2..1e-8 show bounded two-wing motion with positive finite-time LE (~1.06–1.15)","level":"illustrated","scope":"d=10 only; RK4 h=0.0025 and Dormand–Prince 5(4); T as recorded in pilot log"}],"open":["membership of these orbits in the basin of the same attractor as the published orbit","definition-level refutation"],"script":"code/pilot (GPT) + code/independent_check_dong2022_547.py"},"coding":{"codebook_version":"1.0","coder":"pilot","date":"2026-12-09","confidence":"medium"}}
```


---

# §8 — Concepts, Classes and Verdict Dictionary (kod kitabı)

> Kart çıkarımının ve sentezin ortak dili. `02_CODEBOOK` şemasındaki kategorik alanların tanımları ve karar kuralları burada. Kod kitabı sürümü: **1.2** (10 Aralık 2026). v1.1 → v1.2: denetimli yöntem sözlükleri ve `methods_other` (§8.7); `definition_used` alt alanları; sonlu tarama `scope` alanları (denge, r, T, yönler, çözücü, hedef küme); `reached_at_radius` için kesit uyarısı; vacuous/refuted merdiven dışı; L3 paydası (§7.4b); kurallar 9–12 (§8.6). Önceki sürüm notu: v1.0 → v1.1: üst düzey `coding` alanı zorunlu (§7.3); `claim_type`'a `hidden_transient_chaos` ve `hidden_sna` (§7.4); L1/L2 katalog istisnası (§7.4); geçici kaos/SNA için hüküm eşlemesi (§8.5). Hüküm sözlüğüne yeni değer eklenmedi.

## 8.1 Temel tanımlar (çalışma tanımları — sentezde kaynaklarla kesinleştirilecek)
| Terim | Çalışma tanımı | Kaynak |
|---|---|---|
| Çekici (attractor) | Kapalı, değişmez, bir açık komşuluğu (veya pozitif ölçülü bir kümeyi) kendine çeken küme; varyantlar Milnor 1985'te | `[DOĞRULANACAK: L1-H0 Milnor]` |
| Havza (basin) | Yörüngeleri çekiciye yakınsayan başlangıç koşulları kümesi | `[STANDART]` |
| Öz-uyarılmış (self-excited) | Havzası bir dengenin herhangi bir açık komşuluğu ile kesişen çekici | `[DOĞRULANACAK: Leonov–Kuznetsov 2013]` |
| Gizli (hidden) | Öz-uyarılmış olmayan çekici; dengesiz sistemlerdeki çekiciler bu tanımla gizlidir | `[DOĞRULANACAK]` |
| Kaotik çekici | Üzerinde hassas bağımlılık / pozitif Lyapunov üssü olan çekici (tanım varyantları kartlanacak) | `[DOĞRULANACAK]` |
| Garip ama kaotik olmayan çekici (SNA) | Geometrik olarak garip, Lyapunov üssü pozitif olmayan çekici | `[DOĞRULANACAK: Grebogi vd. 1984]` |
| Uzun kaotik geçici | Kaotik saddle (eyer küme) yakınında uzun süre kalıp sonra başka bir çekiciye kaçan hareket | `[DOĞRULANACAK: Lai–Tél 2011; Tél 2015]` |

## 8.2 Denge sınıfları (`equilibrium_class`) ve tanımın gerektirdiği
| Kod | Sınıf | Gizlilik koşulu ne anlama gelir | Çekicilik ve kaos |
|---|---|---|---|
| `none` | Dengesi olmayan sistem | **Boş olarak sağlanır** (hiç denge yok). Verdict: `vacuous_no_equilibria`. "Gizli" demek ek bilgi taşımaz. | Ayrıca kanıt gerektirir |
| `isolated_all_stable` | Yalnızca yerel asimptotik kararlı dengeler (liste eksiksizse) | Ayrı bir çekici varsa, kararlı dengelerin küçük komşulukları kendi havzalarındadır → gizlilik **analitik** olarak sağlanır. Verdict: `conditional_on_attraction` (çekicilik açıksa) veya `analytic` | Çekicilik kritik (uzun geçici riski) |
| `isolated_with_unstable` | En az bir kararsız denge (eyer, eyer-odak) | Asıl test burada: kararsız manifoldların hangi havzaya gittiği | Ayrıca kanıt gerektirir |
| `curve` / `surface` | Denge eğrisi/yüzeyi (sürekli denge kümesi) | Tanım noktasal geçerli kalır; ama sonsuz sayıda denge komşuluğunu doğrulamak zorlaşır; hiperbolik olmayan dengeler belirsizlik yaratır | Ayrıca kanıt gerektirir |
| `mixed` | Yukarıdakilerin birleşimi | Bileşen bazında | |
| `unknown` | Kaynak dengeleri vermiyor ve kodlayıcı kontrol edemedi | Verdict genellikle `indeterminate` | |

**Kural [KARAR]:** `equilibrium_class` kodlanmadan önce dengelerin **eksiksiz** sayıldığı kontrol edilir (özellikle çarpanlara ayrılan dallar: x=0 vb.). Kontrol edilemediyse `equilibria.checked_by_coder=false` ve sınıf, kaynağın beyanına göre kodlanır ama `limitations`'a not düşülür.

## 8.3 Kanıt merdiveni (her bileşen için) — Şekil 1'in iskeleti [KARAR]
| Basamak | Çekicilik | Kaos | Havza erişimi (gizlilik) |
|---|---|---|---|
| **Kanıt / doğrulanmış hesap** (`proved`) | Belirtilen değişmez kümenin bir bölgeyi çektiğinin kanıtı | Aday kümede ya da açıkça belirlenmiş değişmez altkümede kaos sertifikası (atnalı, bilgisayar destekli kanıt) | Dengelerin eksiksiz sayımı + her denge için aynı çekicinin havzasından ayrık komşuluk |
| **Sonlu test** (`measured`) | Çok başlangıç, çok çözücü, çok ufuk; kaçış yoksa ufukta sağdan sansürlü gözlem | Sonlu-zaman Lyapunov tahmini + tamamlayıcı tanılar; pencere, çözücü, duyarlılık raporlu | Belirtilen yön, yarıçap, zaman ile örnekleme; erişim/erişmeme + hedef havzaya üyelik kanıtı |
| **Yalnızca görsel** (`only_drawn`) | Faz portresi | Faz portresi / bifurkasyon diyagramı | Havza kesiti görseli (özellikle dengeleri içermeyen düzlemde) |
| **Olumsuz hüküm** | Kaçış gözlendi → o çekicilik yorumu çürür | Garip-kaotik olmayan / periyodik → kaos desteklenmez | Dengeye keyfî yakın havza noktaları → tanım düzeyinde çürütme |

## 8.4 Kavram ve tuzak kodları (`concepts`, K01–K15)
| Kod | Ad | Kodlama kuralı |
|---|---|---|
| K01 | Tanım / tanım varyantı | Kaynak gizli/öz-uyarılmış tanımını veriyor, değiştiriyor ya da tartışıyorsa |
| K02 | Eksik denge sayımı | Kaynak dengeleri eksik listeliyor (kodlayıcı tespit etti) veya kaynak bu tuzağı tartışıyor |
| K03 | Uzun kaotik geçici | Çekici sanılan hareketin geçici olduğu gösteriliyor/tartışılıyor |
| K04 | Garip ama kaotik olmayan | SNA tartışması |
| K05 | Dengesiz sistem (boş sağlanma) | Sistemde denge yok |
| K06 | Denge sürekliliği | Denge eğrisi/yüzeyi |
| K07 | Bilinen sisteme denklik | Dönüşümle bilinen aileye indirgenme (gösterilen ya da tartışılan) |
| K08 | Sonlu taramanın asimetrisi | Sonlu taramanın kanıtlayamayacağı tartışılıyor ya da gizlilik yalnızca sonlu taramaya dayanıyor |
| K09 | Dengeleri içermeyen havza kesiti | Gizlilik, en az bir dengeyi içermeyen düzlemdeki kesitle destekleniyor |
| K10 | Çoklu kararlılık | Birlikte var olan çekiciler |
| K11 | Fiziksel / deneysel gerçekleme | Devre/mekanik deney veya devre benzetimi |
| K12 | Analitik yerelleştirme | Describing function, harmonik doğrusallaştırma vb. |
| K13 | Sayısal güvenilirlik | Çözücü, tolerans, ufuk, gölgeleme, hassasiyet tartışması |
| K14 | Hedef kimliği ve havza üyeliği | Benzer faz portresi / Lyapunov değeri ≠ aynı çekicinin havzası; bu ayrım tartışılıyor ya da eksik |
| K15 | Değişmezlik ile çekicilik ayrımı | Atnalı/değişmez küme kaosu ile çekicilik kanıtının ayrımı |

Yeni K kodu ancak `00_MASTER` karar günlüğüne yazılarak eklenir (doygunluk ölçütü K kodlarına bağlı).

## 8.5 Hüküm sözlüğü (`assessment.*.verdict`)
### Çekicilik
| Değer | Ne zaman |
|---|---|
| `established` | Kanıt veya doğrulanmış hesap var (`proved`) |
| `finite_time_support` | Çok başlangıç/ufuk/çözücü ile kaçış gözlenmedi; ufukta sağdan sansürlü (`measured`) |
| `single_run_only` | Tek yörünge / tek başlangıç (`measured` ama zayıf) |
| `image_only` | Yalnızca faz portresi (`only_drawn`) |
| `escape_observed` | Kaçış gösterildi → o çekicilik yorumu çürür. Kaynağın kendisi kümeyi geçici kaos olarak gösteriyorsa da bu değer kullanılır (`hidden_transient_chaos` blokları; `basis`'e "source reports transient") |
| `unassessable` | Bilgi yetersiz |

### Kaos
| Değer | Ne zaman |
|---|---|
| `established_in_scope` | Atnalı / bilgisayar destekli kanıt; kapsam (hangi küme) belirtilir |
| `numerical_support` | Lyapunov tahmini ve tamamlayıcı tanılar, yöntem raporlu |
| `weak_numerical` | Tek LE değeri, yöntem/pencere/çözücü belirsiz |
| `image_only` | Yalnızca görsel |
| `not_supported` | SNA, periyodik, sıfır/negatif LE gösterildi (`hidden_sna` blokları: kaynak SNA'yı kendisi gösterdiyse bu değer; `basis`'e "source reports SNA") |
| `unassessable` | |

### Havza erişimi (gizlilik)
| Değer | Ne zaman |
|---|---|
| `analytic` | Denge listesi eksiksiz ve gizlilik koşulu analitik olarak kuruldu (ayrı çekici dahil) |
| `conditional_on_attraction` | Denge listesi eksiksiz, tüm dengeler yerel asimptotik kararlı; ayrı çekicinin varlığı açık |
| `not_reached_at_radius` | Sonlu örneklemede erişim gözlenmedi; `scope` zorunlu (v1.2: denge kimliği, r, T, yönler, çözücü, hedef küme kimliği; kaynakta yoksa `"not_stated"`) |
| `reached_at_radius` | Sonlu örneklemede bir dengenin r-komşuluğundaki **noktalardan başlayan yörüngelerin** aday kümeye eriştiği gözlendi; `scope` zorunlu (yukarıdaki gibi); aynı çekiciye üyelik `basis`'te ayrıca belirtilir. v1.2: Kesitte denge noktasının (veya denge doğrusu/yüzeyi üzerindeki noktaların) havza rengiyle boyanmış görünmesi tek başına erişim değildir; denge noktasının yörüngesi sabittir. Böyle bir görsel en fazla `image_only` olur. |
| `refuted_definition` | Bir dengenin aynı çekicinin havzasının kapanışında olduğu gösterildi (ör. kararsız manifold aynı havzaya giriyor) |
| `vacuous_no_equilibria` | Denge yok; koşul boş sağlanır |
| `image_only` | Yalnızca havza kesiti görseli |
| `indeterminate` | Tanım, hedef veya havza kanıtı hüküm vermeye yetmiyor |

**Gösterim kuralı (v1.2):** `vacuous_no_equilibria` (koşulun boş sağlanması) ve `refuted_definition` (olumsuz matematiksel sonuç) kanıt merdiveninin basamakları değildir; tablolarda merdivenden ayrı satır grubunda verilir.

### Denklik (`equivalence.status`)
`not_checked` / `none_found` (hangi dönüşümler denendi `scope`'ta) / `exact` / `partial`.

## 8.6 Kodlama karar kuralları (kısa)
1. Kaynağın iddiası ≠ bizim hükmümüz. İddia `claim_*` alanlarında, hüküm `assessment`'ta.
2. Varsayılan: hüküm yalnızca kaynağın sunduğu kanıta göre verilir. Kendi hesabımız `illustrated:` önekiyle `basis`'e yazılır.
3. Tek yörüngeden alınan Lyapunov değeri çekiciliği kanıtlamaz (K14/K15).
4. Havza kesiti en az bir dengeyi içermiyorsa → K09 ve gizlilik hükmü en fazla `image_only`.
5. Dengesiz sistemde gizlilik hükmü daima `vacuous_no_equilibria`.
6. Kararlı dengeli sistemde gizlilik hükmü çekicilikten bağımsız verilmez → `conditional_on_attraction`.
7. Emin olunmayan her alan `"TO_CHECK"` bırakılır, tahmin yazılmaz.
8. Kodlayıcı atlanmış bir kararsız denge bulduysa ama erişim testi yapılmadıysa → `hiddenness.verdict = "indeterminate"` + `limitations`: "equilibrium list incomplete; original rationale invalid". Erişim testi yalnızca vaka kutuları için ana projede yapılır ve sonucu `assessment`'ı DEĞİŞTİRMEZ; `reviewer_illustration` bloğuna yazılır (Dong kartı bu durumda). Kutu metni iki katmanı ayrı anlatır.
9. (v1.2) `claim_type = hidden_transient_chaos` yalnızca kaynak kümeye açıkça "hidden" (gizli) diyorsa kullanılır; kaynak kümeyi yalnızca geçici olarak sunuyorsa `other`.
10. (v1.2) Kaynak bir tanım alıntılayıp uygulamada gevşetiyorsa (ör. havzanın dengeyle "küçük parçalarda" kesiştiğini kabul edip yine "gizli" diyorsa) `definition_used.reading = "computational"` ve `applied_as` alanı doldurulur. Hüküm katı tanıma göre verilir.
11. (v1.2) Koordinat dönüşümüyle denklik yalnızca global olarak tersinir ve düzenli dönüşümler için `exact` kodlanır; tekil dönüşüm denge sayısını değiştirebilir, `partial` + `scope`'ta tekilliğin yeri.
12. (v1.2) Yöntem alanlarında yalnızca §8.7 sözlüğü kullanılır; sözlükte karşılığı yoksa `other` + `methods_other`. Çekicilik kanıtı olmayan yöntemler (Lyapunov üsleri, Poincaré, bifurkasyon diyagramı) `evidence_attraction`'a yazılmaz.

## 8.7 Denetimli sözlükler (v1.2)

**`evidence_attraction.methods`**
| Değer | Anlamı | v1.1'deki karşılıkları (eşleme) |
|---|---|---|
| `single_trajectory` | Tek (ya da birkaç seçilmiş) yörünge, faz portresi, zaman serisi | single_trajectory, single_trajectory_from_PP, single_trajectory_from_PP_curve, phase_portrait, time_series, trajectory_along_continuation |
| `multiple_ics_on_set` | Küme çevresinde çok sayıda başlangıç noktası | multiple_ics, multiple_trajectories_near_set, monte_carlo_ball_sampling |
| `grid_near_set` | Kümeyi içeren kutuda düzenli ızgara, varış yerine göre sınıflama | grid_of_ics_in_cuboid, grid_classification_by_attractor |
| `basin_slice` | Havza kesiti ya da 3B havza görseli | basin_slice, basin_map, basin_cross_sections, basin_colouring, basin_sections, basin_graphical_3D |
| `continuation` | Parametre sürekleme ile kümeyi izleme | continuation, continuation_tracking, numerical_continuation, HBM_initial_point_with_continuation, bifurcation_trees_with_inheritance |
| `escape_scan` | Uzun ufukta kaçış/çöküş taraması | (yeni) |
| `transient_scaling` | Geçici süre dağılımı / kriz yakınında ölçekleme | transient_time_study, transient_time_scan |
| `analytic_bound` | Soğurucu küme, Lyapunov fonksiyonu, analitik sınır | absorbing_set, analytic_argument |
| `hardware_or_circuit` | Devre benzetimi ya da deney (osiloskop) | circuit_simulation_Multisim, oscilloscope_phase_portraits, oscilloscope_portrait |
| `numerical_robustness` | Adım/çözücü/tolerans değişimi, Filippov modellemesi | step_size_variation, numerical_modelling_Filippov |
| `other` | + `methods_other` | other |
Çekicilik alanından çıkarılacaklar: LE_spectrum, finite_time_LE, poincare, bifurcation_diagram → `evidence_chaos`'ta yoksa oraya eklenir.

**`evidence_chaos.methods`**
`LE_spectrum` (v1.1 `spectrum` ve `LE_spectrum` birleşir) · `LE_benettin` · `LE_wolf` · `LE_finite_time` · `LE_unspecified` (v1.1 `LE_TO_CHECK`: Lyapunov değeri var, yöntem yok) · `lyapunov_dimension` · `0-1` · `poincare` · `bifurcation` · `power_spectrum` · `phase_portrait` · `horseshoe` · `computer_assisted_proof` · `other` (+ `methods_other`). v1.1'deki `other` değerleri kartın `le_values` / `basis` metnine bakılarak yeniden eşlenir; karşılık yoksa `other` kalır.

**`evidence_hiddenness.methods`**
`basin_slice` · `neighbourhood_sampling` · `unstable_manifold` (kararsız manifold/ayırıcı boyunca başlatma) · `analytic_argument` · `describing_function` · `continuation` · `hardware_ic_control` · `none` · `other` (+ `methods_other`).

**`definition_used` alt alanları**
| Alan | Değerler | Not |
|---|---|---|
| `equilibria_scope` | `all` / `unstable` / `not_stated` | Tanım tüm dengeleri mi, yalnızca kararsızları mı sayıyor (Kuznetsov 2020 ↔ Dudkowski vd. 2016) |
| `instability_criterion` | `linear` / `lyapunov` / `not_stated` / `not_applicable` | `equilibria_scope = unstable` ise anlamlı; diğerinde `not_applicable` |
| `neighbourhood` | `open_neighbourhood` / `small_neighbourhood` / `fixed_radius` / `not_stated` | Tanımdaki komşuluk ifadesi |
| `reading` | `strict` / `computational` / `not_stated` | Kaynak tanımı katı mı uyguluyor, "hesaplama anlamında" mı (kural 10) |
| `applied_as` | serbest metin, ≤ 25 kelime | Uygulamada ne yapıldığı |
