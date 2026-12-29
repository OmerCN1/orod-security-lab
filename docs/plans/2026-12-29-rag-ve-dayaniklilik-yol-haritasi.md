# OROD yol haritası: RAG, dayanıklılık, ikinci model

Tarih: 2026-12-29 · Durum: **onaylandı** · Faz 0, 1, 2 ve 3 tamamlandı (2026-12-29).
Gemini ve Codex planı kodla karşılaştırarak eleştirdi; kabul edilenler işlendi (en altta).

## Amaç

OROD'u iki konuda gösterilebilir hale getirmek: katkısı ölçülmüş bir RAG ve bir parçası
bozulunca ne yaptığı görünen bir ajan ekibi. Ölçüt özellik sayısı değil: her yeni parçanın
işe yarayıp yaramadığını gösteren bir sayı olması.

## Bugünkü durum (kodla doğrulandı)

| İddia | Sonuç | Kanıt |
|---|---|---|
| RAG yanlış kaynakta arıyor | Doğru | Chroma'da yalnızca OSV paket duyuruları var. Koleksiyon kalıcı ve filtresiz: önce taranan projelerin duyuruları da gelebilir. Benzerlik eşiği yok (`adapters/vector/chroma.py`). |
| Testlerde modele duyuru gitmemiş | Doğru | Eval, OSV'yi vektör deposu olmadan kuruyor (`evals/runner.py`, `run_suite`). RAG testlerde hiç çalışamıyor. |
| Model çökünce çalışma duruyor | Doğru | `propose_patch` hatası yakalanmıyor, çalışma `failed` oluyor (`application/run_analysis.py`, `_execute`). Bulgular kayıtlı kalıyor, ama yama adımına dönülemiyor. |
| Tarayıcılar sırayla çalışıyor | Doğru | `security` düğümündeki `for` döngüsü. OSV ayrıntıları da tek tek indiriliyor. |
| Yalnızca Developer model kullanıyor | Doğru | `ports/llm.py` içinde tek iş var: `propose_patch`. |

Listede olmayan, incelemede çıkan sorunlar:

1. **Bağlam boyutu ayarlı değil.** Ollama çağrısında `num_ctx` yok; bir duyuru 20.000 karaktere
   kadar isteme girebiliyor. Sığmayan istem kırpılabilir. (Koddan çıkarım, denenmedi.)
2. **Ollama çağrısına zaman aşımı verilmiyor.** `llm_timeout_seconds` yalnızca Anthropic'e gidiyor.
3. **Bozuk model cevabı tekrar denenmiyor.** "Yama yok" sayılıp doğrudan incelemeye geçiliyor.
4. **Reddedilen yamada `agent_completed` yazılmıyor** (`graph/builder.py`, `PatchRejectedError` kolu).
   `AGENTS.md` kuralına aykırı.
5. **Embedding ön ekleri eksik.** `nomic-embed-text`, `search_query:` ve `search_document:` bekliyor.
6. **Arama hatası sessiz.** Hata olursa bağlam boş kalıyor, olay kaydı yok.
7. **Model yalnızca bulgunun olduğu dosyaları görüyor.** Düzeltmesi başka dosyada olan vakalar çözülemez.
8. **Kalan 2 başarısız vaka RAG'ın çözeceği türden görünmüyor:** yanlış kapsamda `import os` ve bozulan dosya adı.
9. **6 vakanın testi yok**, hepsi düzeltme vakası. Yalnızca tarayıcı sonucuyla "çözüldü" sayılıyorlar.
10. **`qwen2.5-coder:14b` şu an bu makinede yüklü değil.** Ölçümden önce indirilmeli.

## Sıralama

Listeden farkım: zor vakalar RAG'dan **önce** gelmeli, yoksa RAG'ın yararı ölçülemez.
Dayanıklılık da öne alınmalı: bağımsız ve demoda en görünür parça.

### Faz 0: Zemin (küçük) — tamamlandı

1. Modeli indir, **hiçbir şeye dokunmadan** 15/17'yi yeniden üret:
   `make eval MODELS="--model qwen2.5-coder:14b"`.
2. `num_ctx`, Ollama zaman aşımı, eksik `agent_completed` ve bozuk cevabın ikinci denemesini düzelt.
3. Paket duyurularını kod bulgularının isteminden çıkar.
4. Testi olmayan 6 vakadan mümkün olanlara test ekle, sonucu yeniden ölç.

**Bitti sayılır:** Önceki ve sonraki sonuç kayıtlı, fark varsa açıklanmış.

### Faz 1: Çökünce toparlanma (orta) — tamamlandı

- Hataları ikiye ayır: geçici (bağlantı, zaman aşımı, 5xx) ve kalıcı (model yok, anahtar yanlış).
- `LLMProvider` portunu saran katman: geçici hatada artan beklemeyle en çok 3 deneme ve toplam süre
  sınırı; sonra ya da kalıcı hatada `OROD_FALLBACK_MODEL`. İptal her an çalışmalı.
- LangGraph `RetryPolicy` kullanma: `developer` düğümü yamayı geri alıp olay yazıyor, baştan
  çalıştırmak bunları tekrarlar.
- Yedek de yoksa çalışma, bulgular görünür şekilde "model kullanılamadı" diye bitsin.
- Yamayı hangi modelin yazdığı ve token sayısı model başına kaydedilsin. Hata metni ayıklansın.
- Eval'de yedek kapalı olsun, yoksa modeli değil yedeği ölçeriz.
- Bulut modeli yalnızca kullanıcı açıkça ayarladıysa yedek olabilir; kod makineden çıkar.

**Bitti sayılır:** İki ayrı senaryo panelde görünüyor ve testli:
(a) ana model cevap vermiyor → yedek model bitiriyor;
(b) Ollama tamamen kapalı → denemeler görünüyor, çalışma düzgün bitiyor. (Aynı Ollama'daki yedek de kapanır.)

### Faz 2: Zor vakalar (orta) — tamamlandı

- Önce **12 vaka**: framework'e özgü düzeltme (SQLAlchemy, Django, Flask, Jinja2), birden çok bulgu,
  doğru düzeltmesi tahminle bulunamayan durumlar.
- Eval'de Semgrep kapalı ve `demo://` için boş dönüyor. Ya sabitlenmiş yerel kurallarla açılmalı ya da
  Bandit'in yakaladığı vakalar seçilmeli. Framework paketleri test ortamına eklenmeli.
- Her vakada davranış testi ve ayrı bir saldırı testi. Saldırı testi yalnızca puanlamada kullanılır,
  modele ve onarım adımına gösterilmez.
- Vakalar "model bunda başarısız" diye değil, baştan yazılmış ölçütlerle seçilir.
- Gerçek CVE'ler için Vul4Py ve PatchEval'e bakılır; lisans ve kurulum maliyeti uygunsa birkaçı alınır.

**Bitti sayılır:** RAG'sız sonuç yeni vakalarda kayıtlı.

**Sonuç:** RAG'sız 0/12, tekrarında aynı. İki yama doğrulamadan geçti ama güvenli değildi. Vakalar Bandit'in
yakaladığı ve kurulu paketlerle çalışan konulardan seçildi; Django, Flask ve Semgrep bu yüzden yok. Gerçek CVE
alınmadı: bu kümeler proje başına ayrı ortam kurulumu ister.

### Faz 3: RAG (büyük, üç adım) — tamamlandı

**3a. Rehberler.** Desteklenen CWE'ler için kısa düzeltme rehberleri; her parçada CWE, framework, kaynak
adresi, sürüm. Yeni Chroma koleksiyonu. Semgrep "CWE-89: ..." yazdığı için CWE biçimi eşitlenir.
OWASP Cheat Sheets CC BY-SA 4.0: ayrı klasör, atıf ve lisans dosyası.

**3b. Arama ölçümü (ucuz, düzeltme modeli gerekmez).** Gerçek tarayıcı çıktılarından yaklaşık 40 etiketli sorgu.
Karşılaştır: CWE'den doğrudan seçim, embedding, kelime + embedding, üstüne yeniden sıralama.
Ölç: Hit@3, MRR, rehber yokken yanlış rehber getirme oranı, süre.
Yeniden sıralama için Ollama'da yerleşik bir uç bulamadım; `onnxruntime` ile küçük bir cross-encoder
denenir ve doğrudan bağımlılık olarak eklenir. Ölçümde kazandırmayan parça kalmaz.

**3c. Düzeltme başarısı.** Üç kol: RAG yok, CWE'den doğrudan rehber, 3b'nin kazananı.
Aynı istem biçimi, aynı token sınırı, aynı model sürümü; hazır onarım kuralı (B607) kapalı.
Sonuçlar vaka vaka eşleştirilir. 12 vakada bir vaka yaklaşık 8 puan eder: küçük fark kanıt sayılmaz,
fark belirsizse vaka sayısı artırılır.

**Bitti sayılır:** İki tablo README'de. RAG yarar sağlamazsa o da yazılır.

**Sonuç:** Doğru rehberi ilk sıraya koyma: kuralla arama 44/57, embedding 40/57, kural + modele seçtirme
54/57. Embedding bu yüzden ürüne girmedi (ADR 0014). Düzeltme: 15/29'dan 16/29'a; zor vakalar 0'dan 2'ye,
temel vakalar 15'ten 14'e. Fark küçük, kanıt sayılmaz. Kalan hatalar artık çoğunlukla bilgi değil, düzenleme
hatası (tanımsız ad, eksik import, dosyadan yanlış alıntı).
**Plandan sapmalar:** Rehberler OWASP metni değil, kendi cümleleriyle yazıldı; ayrı lisans dosyası gerekmedi.
58 rehber için Chroma koleksiyonu açılmadı. Cross-encoder denenmedi, çünkü model dosyası indirmek gerekiyordu;
yeniden sıralamayı zaten yüklü olan model yaptı. B607 onarım kuralı açık kaldı, üç kolda da aynı çalışıyor.

### Faz 4: Paralel tarama (küçük)

- Tarayıcılar ve OSV aynı anda, olay sırası sabit. Biri bozulursa diğerleri sürer (bugünkü gibi).
- Kazanç en yavaş tarayıcıyla sınırlı; önce ve sonra gerçek bir depoda ölçülür.

### Faz 5: İkinci model denetimi (orta, isteğe bağlı)

- Yeni `critic` ajanı (`reviewer` adı insan onayında). Doğrulamadan geçen yamaya bakar:
  "davranış değişti mi, hangi satırda?"
- **Yalnızca itiraz edebilir**, doğrulamadan kalan yamayı geçiremez.
- Farklı model ailesi. Panel ve olay sözleşmesi altıncı ajan için güncellenir.
- Yaklaşık 20 iyi, 20 kötü yamayla yakalama ve yanlış alarm oranı ölçülür. Ölçülene kadar yalnızca insana not düşer.

### Faz 6: Vitrin (küçük)

README'nin başına sayılar, yeni demo (modelin çökmesi ve toparlanması dahil), CV maddeleri.
Her fazda testler, gerekirse ADR ve `docs/STATUS.md` güncellenir.

## Yapılmayacaklar

- Vektör veritabanını veya LangGraph'ı değiştirmek, yeni dil desteği.
- Paralel Developer ajanları: yerelde tek model çalışırken kazanç az, yama çakışması riski var.
- Modele test yazdırma: ayrı bir güvenlik kararı ister. (Yama adımını taramasız tekrarlama Faz 1'de eklendi.)

## Asgari sürüm

Faz 0, 1, 2, 3 ve 6. Faz 4 ve 5 CV'ye koymak için şart değil.

## Eleştiriden sonra değişenler

- Kabul: ilk iş ölçüm; vaka sayısı 25-30'dan 12'ye; düzeltme deneyi 5 koldan 3'e; ikinci model isteğe bağlı;
  Ollama kapanınca yedeğin de kapanacağı; eval'de vektör deposu ve Semgrep olmaması.
- Kabul edilmedi: embedding'i ancak doğrudan rehber yetmezse denemek. Arama ölçümü ucuz ve hedeflenen
  becerinin kendisi; yalnızca kazanan yöntem ürüne girer.
