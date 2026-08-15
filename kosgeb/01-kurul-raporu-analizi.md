# Kurul değerlendirme raporu — teşhis (ürün dosyası 1515866)

**Kaynak:** KOSGEB *İş Geliştirme Desteği Kurul Değerlendirme Raporu*, 15 Ağustos 2026  
**Proje no:** 1515866  
**Proje adı:** İleri Teknoloji Tabanlı Yazılım Geliştirme Projesi  
**Başvuran:** Abdurrahman Barış Öker  
**Ürün (bu depo):** Fi-le Mimarlık & Yazılım — *Duvar Metraj Pro* / inşaat metraj analizi (`com.filemimarlik.metrajpro`)

Aynı gün ikinci rapor: proje **1584100** (*Yazılım Şirketi Kurumsal Kapasite ve İş Geliştirme Projesi*). Karşılaştırma ve “hangisini yeniden gönderin” kararı: [03-iki-basvuru-karsilastirma.md](03-iki-basvuru-karsilastirma.md). Bu belge 1515866 ürün dosyasının teşhisidir.

Rapor, kurul üyelerinin *Kurul Değerlendirme Formu* puanlarını **aynı dönem başvurularının ortalamasıyla** karşılaştırır. “Öne çıkan yönler” = dönem ortalamasının üzeri; “İyileştirmeye açık alanlar” = dönem ortalamasının altı.

Sistemdeki kurul puanı: **44,60 / 100**. Jüri eşiği 50; bu ret jüriye gitmeden kesilir. İki dosya da Cursor ile yazılmış olmanın kalıbını taşır — [04-44-60-ve-ucuncu-deneme.md](04-44-60-ve-ucuncu-deneme.md).

## 1. Süreç: bu rapor ne anlama gelir

Girişimci Destek Programı Uygulama Esasları’na göre:

1. Her kurul üyesi başvuruyu 100 üzerinden puanlar; aritmetik ortalama **kurul puanıdır**.
2. Kurul puanı **50 ve üzeri** olanlar sıralamaya girer; jüriye ülke genelinde ilk 1.000 / il bazında ilk 6 proje davet edilir (2026 çağrı duyuruları).
3. Jüri de 100 üzerinden puanlar; jüri puanı 50+ olanlar arasında ülke ilk 500 / il ilk 3 desteklenir.
4. **İş Geliştirme Desteği’nde itiraz yoktur.** Kontrol ve değerlendirme nihaidir.
5. Destek alamayan işletme, koşulları taşıdığı sürece **sonraki dönemde yeniden başvurabilir**.
6. İş geliştirme başvurusu işletme kuruluşundan itibaren **üç yıl** içinde yapılmalıdır.
7. NACE: imalat **veya** 61 / 62 / 63 / 72 (yazılım projesi için tipik olarak **62 — Bilgisayar programlama**).
8. Video: en fazla **10 dakika**; proje sunumu + işyeri görünümü + üretim/hizmet sunum aşamaları.

Bu raporun tarihi (Ağustos 2026), 2026 yılı 2. dönem çağrısının (20 Nisan–8 Mayıs 2026) kurul puanlama penceresine denk gelir. Sonraki çağrı tarihini [kosgeb.gov.tr](https://www.kosgeb.gov.tr) duyurularından izleyin.

**Pratik sonuç:** Kurul puanı **44,60**. 25 kriterden çoğu dönem ortalamasının altında. Jüri kapısı 50’de kapanır; fark 5,40 puandır ve icra maddelerindedir. Asıl iş, Cursor’a üçüncü bir şablon yazdırmak değil; bir sonraki çağrıya **sizin sayı, teklif ve videonuzla** tek ürün dosyası girmektir.

## 2. Kurulun fiilen söylediği şey

Öne çıkan 5 madde ürünün **fikrini** onaylıyor: inşaat metrajında gerçek bir sektör sorunu var, çözüm yaygınlaşabilir, katma değer ve ihracat anlatısı dönem ortalamasının üstünde, konum lojistik olarak uygun bulunmuş.

Kalan 20 madde ise **icrayı** reddediyor: kim yapacak, hangi sırayla, hangi parayla, hangi riskle, hangi video kanıtıyla. Kurul; “ihtiyaç doğru, plan inandırıcı değil” demiş.

Mevcut üründe kurulun (video + başvuru metni üzerinden) görmüş olması beklenen boşluklar:

- Mekanik ve elektrik sekmeleri hâlâ “yakında eklenecek”.
- İş kalemleri listesinde otomatik hesap bugün fiilen **Bims Blok Duvar** ile sınırlı.
- ÇŞB keşif / 4734 KİK yaklaşık maliyet işi depoda taslak PR düzeyinde; ana dalda yok.
- Uygulama Streamlit + Capacitor kabuğu; “ileri teknoloji yazılım” iddiası, çalışan prototip ve 36 aylık yol haritası olarak ayrıştırılmazsa abartı gibi okunur.
- Tek kişi / ince personel ve finansal tablo, 1,5 milyon TL bandındaki geri ödemeli destek için yetersiz görünmüş olabilir.

Yeniden yazım kuralı: **bugünkü ürün = 0. faz (çalışan prototip)**; destek istenen iş = 36 ayda prototipi ticari ürüne çevirmek. Kurulu “zaten bitmiş ürün” ile “henüz fikir” arasında bırakmayın.

## 3. Öne çıkan yönler (koruyun, sayısallaştırın)

Bu beş maddeyi sonraki dosyada silmeyin; her birine **kanıt ve rakam** ekleyin.

| Kod | Kriter | Neden öne çıkmış olabilir | Sonraki dosyada güçlendirin |
| --- | --- | --- | --- |
| 3.15 | Konumun lojistik uygunluğu | Yazılım işi mekân bağımsız; ofis/şantiye erişimi yeterli görülmüş | İşyeri adresi, uzaktan hizmet modeli, müşteri coğrafyası |
| 3.16 | Sektör sorunu / ihtiyacı | Manuel metraj, hata, süre kaybı kurulca anlaşılmış | Şantiye/müteahhit/mimar için somut kayıp (saat, sapma %) |
| 3.17 | Sektörde yaygınlaştırılabilirlik | SaaS + mobil kabuk ölçeklenebilir | İl → bölge → ulusal lisans modeli, eğitim kanalı |
| 3.20 | Katma değer | Yerli yazılım, keşif süresi düşüşü | Müşteri başına tasarruf, lisans vs. yabancı rakip |
| 3.21 | İhracat katkısı | Yazılım ihraç edilebilir | İngilizce arayüz dönemi, hedef ülke, ilk 24 ay hedefi (abartısız) |

3.21’i “ölçülebilir” kılmak için “ihracat potansiyeli vardır” yetmez. Sonraki dosyada: hedef pazar (ör. Azerbaycan, KKTC, Orta Doğu Türkçe/İngilizce CAD kullanıcıları), ilk ihracat yılı, lisans adedi. Uydurma ciro yazmayın; gerçekçi alt sınır verin.

## 4. İyileştirmeye açık alanlar (kriter kriter)

Kurul formu seçenekleri (Mayıs 2026 Ek-8) ile okuyun. Amaç, her maddede **en üst kutu**ya girecek kanıt üretmektir.

### 4.1 Tecrübe — 3.1 ve 3.2

**3.1** faaliyet alanı (NACE 62 ise **yazılım**) ile CV/ortaklık uyumu.  
**3.2** proje konusu (DXF’ten metraj, keşif, mobil dağıtım) hakkında tecrübe.

Kurul 1515866’da her iki maddeyi de ortalamanın altında bırakmış: yazılım NACE’si ile mimarlık özgeçmişi bağlanmamış **veya** yazılım kanıtı (canlı ürün, mağaza, depo, ekran görüntüsü) ürün dosyasına işlenmemiş.

Aynı gün 1584100’de **3.2 üstte, 3.1 altta**. Kurul “yazılım şirketi işini konu olarak biliyor” demiş, “faaliyet alanı tecrübesi belgelenmiş” dememiş. Ürün dosyasına 3.2 kanıtını (çalışan ürün + işletme) açık yazın; 3.1 için NACE 62 ile aynı kanıtı faaliyet alanı deneyimi olarak tekrar bağlayın.

Yapılacaklar:

- Faaliyet alanı yazılım ise CV’de **yazılım ürün geliştirme** ayrı başlık olsun: canlı URL, iOS/Android kabuk, GitHub, kullanılan yığın (Python, Streamlit, ezdxf, Supabase, Capacitor).
- İnşaat/mimarlık deneyimi silinmesin; bu **alan bilgisi**dir (3.2 ve 3.16’yı taşır). Faaliyet alanı tecrübesinin yerine konmaz.
- Şahıs işletmesi kaydını “uyumsuz” diye çıkarmak 3.1’i zayıflatır. Sicil/vergi kaydı ile ürün kanıtını birlikte tutun.
- Ortak yoksa 3.1’in orta kutusu (ortak tecrübesi) kapalıdır. Ya yazılım tecrübesini belgelendirin ya da bilişim mezunu ortak/personel planını 3.9 ile birlikte yazın.

### 4.2 Amaç–hedef–faaliyet zinciri — 3.3, 3.4, 3.5, 3.6

Kurul formu 3.3’te en düşük kutu: “amaç ve hedefler arasında bağ kurulamamıştır.” 3.4–3.6 da aynı zincirin kırılmasıdır.

Tipik hata: amaç “ileri teknoloji yazılım geliştirmek”, hedef “büyümeyi artırmak”, faaliyet “yazılım almak / personel istihdam etmek”. Bu cümleler her başvuruda var; puan getirmez.

Düzeltme kuralı (paketteki metinler bu kurala göre yazıldı):

```
Amaç (1 cümle, müşteri sorunu)
  → Hedefler (SMART, 36 ay, sayı)
    → Faaliyetler (her hedefe en az 1 faaliyet ID)
      → Beklenen sonuç (başvuru 1.2.4; izlemede esas alınır)
        → Gider (her faaliyet ID’ye bağlı)
```

3.5 için: rakip tablosu (CostX, Cubicost, yerli keşif yazılımları, Excel), sizin farkınız (DXF katmanından otomatik duvar metrajı + ÇŞB/KİK yolu), 36 ay sonra pazar konumu.

3.6 için: beklenen sonuçlar uzun vadeli vizyon değil, **proje bitiminde ölçülecek** çıktılar olsun (modül listesi, mağaza yayını, müşteri sayısı, keşif raporu formatı).

### 4.3 Fizibilite ve altyapı — 3.7, 3.8, 3.9, 3.10

**3.7** ön araştırma: rakip, veri kaynağı (DXF/IFC), ÇŞB birim fiyat, KVKK, mağaza kuralları. “Araştıracağız” değil, “şunlar yapıldı, ekler şunlar.”

**3.8** yazılımda “üretim altyapısı” = geliştirme ortamı, bulut, mağaza hesapları, yedekleme, canlı örnek. Makine parkı boş bırakılırsa yazılım projesinde 3.8 düşer. Mevcut: Streamlit Cloud, Supabase, Apple/Google geliştirici hesabı planı, bu depo.

**3.9** tek girişimci yetmez. Plan: bilişim personeli (KOSGEB tanımı: 4 yıllık bilgisayar / yazılım / elektrik-elektronik / endüstri mühendisliği) + girişimcinin alan uzmanlığı. Personel gideri desteğinde bilişim personeli katsayısı daha yüksektir; bu hem puan hem bütçe kalemidir.

**3.10** geri ödemeli destektir (%80, toplam üst limit çağrıya göre; 2026 duyurusunda 2 milyon TL bandı). Kurul, öz kaynağın KDV + %20 işletme payı + 36 ay sonra geri ödemeyi karşılayıp karşılamadığına bakar. Findeks / işletme değerlendirme raporu eki, son 3 yıl mali tablo, kredi/öz kaynak cümlesi boşsa 3.10 ve 3.14 birlikte düşer.

### 4.4 Plan, gider, risk, sürdürülebilirlik — 3.11, 3.12, 3.13, 3.14

**3.11** 12 dönem × 3 ay. Bütün faaliyetleri “1–12. dönem” işaretlemek zaman planını yanlış saydırır. Kritik yol: önce motor, sonra keşif, sonra mekanik/elektrik, sonra mağaza ve ihracat arayüzü.

**3.12** her gider **tek** faaliyet ID’sine bağlanır. “Yazılım lisansları — genel geliştirme” reddedilir. Örnek: “ezdxf/analiz sunucusu — F2 DXF motorunun sertleştirilmesi.”

**3.13** risk + tedbir ikilisi. Yalnızca “personel bulunamaması” yetmez; DXF çeşitliliği, mağaza reddi, ÇŞB fiyat güncellemesi, tek kişi bağımlılığı, kredi geri ödeme.

**3.14** proje bitince ürünün nasıl satılacağı, destek, güncelleme, yedekleme. 36. ayda gelir modeli yoksa sürdürülebilirlik kısmi/yetersiz kutuya düşer.

### 4.5 Etki maddeleri ki bu dönemde zayıf — 3.18, 3.19, 3.22, 3.23

Bunlar 3.16 / 3.20 / 3.21 ile aynı aile; kurul birini yüksek diğerini düşük vermişse metin **tutarsız** demektir.

| Kod | Kurul ne arıyor | MetrajPro’da somut karşılık |
| --- | --- | --- |
| 3.18 | Başka sektöre uygulanabilirlik | Altyapı/enerji projeleri, kamu keşfi, restorasyon, (ileri faz) tesisat/elektrik metrajı — “her sektöre AI” demeyin |
| 3.19 | Fayda/maliyet | Müşteri tarafı: metraj saati × birim ücret; sizin taraf: destek + öz kaynak vs. 36 ay lisans geliri. Abartılı ciro, maddeyi düşürür |
| 3.22 | Dışa bağımlılığı azaltma | Yabancı BIM/keşif lisansları (CostX, Cubicost vb.) yerine yerli motor; veri yurt içi (Supabase bölgesi net yazın) |
| 3.23 | Ulusal pazar / pay | İlk 12/24/36 ay müşteri hedefi, kanal (mimarlık ofisleri, müteahhit, kamu ihale danışmanı). “Türkiye pazarını almak” yazmayın |

### 4.6 Ek puan — 4.1 ve 4.2

**4.1** formun güncel Ek-8 metninde *Teknogirişim rozeti* (10 puan, sistem verir). Başvuru formundaki “işletme aşağıdaki durumlardan hangilerini sağlamaktadır” kutuları da aynı aile: TÜR deneyim belgesi, TGB, TEKMER, başarılı Ar-Ge/Ür-Ge, Ar-Ge merkezi. Yoksa bu madde dönem ortalamasının altında kalır; itiraz edilmez, **belge üretilir**.

Sonraki çağrıdan önce gerçekçi sıra:

1. Marka tescil başvurusu (MetrajPro / Duvar Metraj Pro).
2. TGB / TEKMER ön başvurusu (ildeki teknopark).
3. Teknogirişim rozeti koşullarını KOSGEB sayfasından kontrol.
4. KVKK metni + gizlilik (mağaza ve 3.7’yi de taşır).

**4.2 video** kurul formunda beş kademe: boş/yanlış → ilgisiz → çok az unsur → çoğunluk → **tam**. Zorunlu üç unsur:

1. Girişimcinin **proje sunumu** (amaç, hedef, ne istenecek).
2. **İşyerinin genel görünümü** (çalışma masası, tabela, ekipman — ev ofisi ise dürüst çekin, boş stüdyo uydurmayın).
3. **Hizmet sunum aşamaları:** DXF yükleme → katman → analiz → metraj / Excel. Mekanik “yakında” ekranını göstermeyin; prototipin çalışan kısmını gösterin, yol haritasını sunumda söyleyin.

Süre: 10 dakikayı aşmayın. 6–8 dakika ideal.

## 5. Öncelik sırası (sonraki çağrıya kadar)

Puanı en çok hareket ettiren işler, başvuru metnini süslemek değil:

1. **Video** (4.2) — tek başına ek puan bandı; mevcut ürünle bugün çekilebilir.
2. **SMART hedef + 12 dönem plan + gider-faaliyet matrisi** (3.3, 3.4, 3.11, 3.12) — pakette taslak var.
3. **Tecrübe dosyası** (3.1, 3.2) — yazılım kanıtı + mimarlık alan bilgisi, çelişkisiz.
4. **Personel ve finans** (3.9, 3.10, 3.14) — bilişim personeli iş ilanı/özlük planı, öz kaynak cümlesi, Findeks.
5. **Fizibilite ekleri** (3.7, 3.8) — rakip tablosu, ekran görüntüsü, mimari şema, canlı URL.
6. **4.1 belgeler** — marka, TGB/TEKMER; yetişmezse dosyada “başvurusu yapıldı, tarih” yazın, “var” demeyin.
7. Ürün: iş kalemi formüllerini ve keşif yolunu en az **demo** düzeyine getirmek, videodaki “hizmet sunumu”nu güçlendirir (3.6, 3.8, 4.2).

`02-yeniden-basvuru-paketi.md` bu maddelerin kopyalanabilir metinleridir. Köşeli parantezleri (`[İl]`, `[NACE]`, `[Tutar]`) kendi sicil ve mali verilerinizle doldurun; uydurma rakam kurulda 3.10 ve 3.19’u tekrar düşürür.
