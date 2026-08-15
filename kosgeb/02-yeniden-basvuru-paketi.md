# Yeniden başvuru paketi — kopyalanacak metinler

Aşağıdaki metinler proje **1515866** kurul geribildirimine göre, mevcut *Duvar Metraj Pro* ürününe bağlanarak yazılmıştır. **Sisteme olduğu gibi yapıştırmayın.** İki ret, dosyanın tamamını Cursor’un doldurmasından geldi; üçüncü denemede köşeli parantez, teklif, Findeks ve video sizin. Ayrıntı: [04-44-60-ve-ucuncu-deneme.md](04-44-60-ve-ucuncu-deneme.md).

**1584100** (*kurumsal kapasite*) çerçevesini sonraki çağrıda tekrar etmeyin. Oradan yalnızca 3.2 kanıtını (yazılım şirketi / ürün geliştirme tecrübesi) bu ürün dosyasına taşıyın.

Canlı ürün (başvuru ve videoda kullanın): `https://mimari-metraj-app.streamlit.app`  
Kurumsal site: `https://filemimarlik.com`  
Uygulama kimliği: `com.filemimarlik.metrajpro`

---

## 0. Projenin kısa tanıtımı (en fazla 100 kelime)

Duvar Metraj Pro, mimari CAD dosyasındaki (DXF) duvar katmanından aks uzunluğu ve duvar alanını otomatik hesaplayan, inşaat iş kalemlerine ve ÇŞB birim fiyatlı keşif / 4734 sayılı KİK yaklaşık maliyet çıktısına giden yerli bir yazılımdır. Bugün çalışan prototip; DXF okuma, katman seçimi, görsel doğrulama, Excel çıktısı ve iOS/Android kabuğunu kapsamaktadır. 36 aylık proje, prototipi ticari ürüne çevirir: tüm kaba/ince iş kalemlerinin kural tabanlı metrajı, mekanik ve elektrik keşfi, mağaza sürümleri ve çoklu kullanıcı. Amaç, şantiye ve ofisteki manuel metraj süresini ve hata payını düşüren, yabancı lisanslara alternatif bir yerli araç sunmaktır.

---

## 1. Beklenen sonuçlar (başvuru 1.2.4)

İzlemede esas alınır; vizyon cümlesi yazmayın.

| No | 36. ay sonunda ölçülecek sonuç | Kanıt |
| --- | --- | --- |
| 1 | DXF duvar motoru üretim kalitesinde: katman eşleştirme, birim (mm/cm/m), kat yüksekliği, aks ve m² çıktısı; en az 20 gerçek proje dosyasında doğrulanmış sapma raporu | Test tablosu, örnek DXF, Excel |
| 2 | İnşaat iş kalemlerinin en az 40’ında kural tabanlı miktar (m, m², m³) — yalnızca Bims değil | Uygulama ekranı, keşif satırı |
| 3 | ÇŞB inşaat birim fiyat listesinden keşif satırı ve KDV hariç yaklaşık maliyet özeti (4734/KİK Madde 9 mantığı) | Excel/PDF çıktı |
| 4 | Mekanik ve elektrik için en az 10’ar keşif kalemi (manuel giriş + DXF’ten türetilen kaba miktar) | Sekme çıktısı |
| 5 | Web + iOS + Android’de aynı iş akışının yayımlanmış sürümü | Mağaza bağlantısı / web URL |
| 6 | KVKK aydınlatma metni, hesap silme, gizlilik politikası yayında | URL |
| 7 | [N] ücretli işletme hesabı veya [N] yenilenen analiz paketi (36. ay) | Fatura / abonelik kaydı |
| 8 | Marka tescil başvurusu sonuçlanmış veya incelemede | TÜRKPATENT evrakı |

---

## 2. Projenin amacı ve gerekçesi (2.13)

**Amaç.** Mimari çizimden (öncelikle DXF duvar katmanı) ölçülebilir metraj ve keşif üretmek; müteahhit, mimarlık ofisi ve kamu ihale hazırlayıcısının manuel sayım süresini ve miktar sapmasını azaltmak.

**Gerekçe.** İnşaatta keşif hâlâ CAD çıktısının elle ölçülmesi veya genel amaçlı yabancı BIM/keşif lisanslarıyla yapılmaktadır. Küçük ofislerde lisans maliyeti yüksektir; Excel şablonları katman ve ölçek hatalarına açıktır. Prototip, duvar aksı ve alanı için bu boşluğu kapatır. Proje, aynı motoru iş kalemleri, ÇŞB pozları ve ileride tesisat/elektrik keşfine genişletir.

**Olmayan iddialar (yazmayın):** “yapay zekâ ile tüm metrajı %100 doğru çıkarır”, “BIM pazarını dönüştürür”, “ilk yılda ihracat lideri”.

---

## 3. Projenin konusu (2.14)

Konu: **yerli, bulut erişimli inşaat metraj ve keşif yazılımı**.

Kapsam içi:

- DXF model uzayından hedef katman geometrisinin okunması ve uzunluk toplanması
- Kat yüksekliği ve çizim birimi ile aks (m) ve alan (m²)
- İş kalemi çarpanları ile m / m² / m³
- ÇŞB poz kataloğu ve KİK uyumlu KDV hariç yaklaşık maliyet
- Kullanıcı hesabı, kredi/abonelik, Excel çıktı
- iOS ve Android’de aynı hizmetin sunumu

Kapsam dışı (36 ay): tam IFC/BIM yetkilendirme, otomatik donatı, sahada lazer tarama. Bunlar risk bölümünde “sonraki ürün” olarak geçer; bütçeye yazılmaz.

Teknoloji yığını (3.7/3.8 kanıtı): Python, Streamlit, ezdxf, matplotlib, pandas, XlsxWriter, Supabase, Capacitor (iOS/Android). Kaynak depo bu başvurunun teknik fizibilite ekidir.

---

## 4. Hedefler (2.15) — 3.3’ü toparlayan SMART liste

Her hedef bir faaliyet ID kümesine bağlıdır.

| ID | Hedef | Sayı / tarih | Faaliyetler |
| --- | --- | --- | --- |
| H1 | DXF motorunu üretim kararlılığına getirmek | 6. ay: 20 test DXF, sapma raporu | F1, F2 |
| H2 | İnşaat iş kalemi motorunu genişletmek | 12. ay: ≥40 kalem otomatik veya yarı otomatik | F3 |
| H3 | ÇŞB keşif + KİK yaklaşık maliyet | 15. ay: KDV hariç özet + keşif Excel | F4 |
| H4 | Mekanik ve elektrik keşif iskeleti | 24. ay: her disiplinde ≥10 kalem | F5, F6 |
| H5 | Mağaza ve web ticari sürüm | 21. ay: iOS ve Android güncel sürüm | F7, F8 |
| H6 | Çoklu kullanıcı / ofis hesabı | 30. ay: işletme bazlı kredi | F9 |
| H7 | Uyumluluk ve sınai mülkiyet | 12. ay: KVKK sayfası; 18. ay: marka başvurusu | F10 |
| H8 | Pazarlama ve ilk gelir | 36. ay: [N] ücretli müşteri | F11, F12 |

---

## 5. Projenin hedeflere, pazara ve rekabete etkisi (2.16) — 3.5, 3.16, 3.23

**İşletme hedefi.** Fi-le Mimarlık & Yazılım’ın gelirini tek seferlik çizim hizmetinden, tekrarlayan yazılım lisansına kaydırmak.

**Pazar.** Türkiye’de mimarlık ofisleri, küçük-orta müteahhitler, yapı denetim ve kamu ihale yaklaşık maliyet hazırlayanlar. Giriş ürünü duvar/kaba yapı metrajı; genişleme keşif ve KİK çıktısı.

**Rekabet (örnek tablo — rakip adlarını güncel tutun):**

| Rakip türü | Örnek | Zayıf yan (sizin açınız) | Sizin fark |
| --- | --- | --- | --- |
| Yabancı keşif/BIM | CostX, Cubicost | Lisans bedeli, TR mevzuatı/ÇŞB yok | TR iş kalemi + ÇŞB/KİK |
| Yerel CAD/statik | İdeCAD, Prota vb. | Metraj tali; keşif odaklı SaaS değil | Metraj-keşif iş akışı |
| Manuel | Excel + ölçek | Hata, süre | Katmandan otomatik uzunluk |

**36 ay pazar etkisi (abartısız):** [İl] ve komşu illerde [N] ofis; ulusal ölçekte web ile [N] kayıtlı kullanıcı. “Pazar lideri” yazmayın.

---

## 6. Başka sektör, katma değer, ihracat, dışa bağımlılık (3.18, 3.20, 3.21, 3.22)

**3.18** Motor (çizgiden uzunluk + kural çarpanı) altyapı, endüstri tesisi ve kamu keşif işlerinde kullanılabilir. İlk dikey: bina inşaatı. İkinci dikey (24. aydan sonra): tesisat/elektrik keşif kalemleri. “Sağlık, finans, her sektör” yazmayın.

**3.20** Katma değer: keşif hazırlama süresinin düşmesi; yerli yazılım istihdamı (bilişim personeli); kamu ihalelerinde şeffaf yaklaşık maliyet.

**3.21** İhracat: 24. aydan sonra İngilizce arayüz (F12). İlk hedef: Türkçe CAD kullanan yakın coğrafya. 36. ay hedefi: [adet] yurt dışı lisans **veya** “ilk ihracat yılı proje sonrası” — hangisi gerçekçiysa onu yazın. 3.21 önceki dönemde görece güçlüydü; rakamı uydurup 3.19’u düşürmeyin.

**3.22** Yabancı keşif lisansına ödenen döviz yerine yerli motor. Veri: kullanıcı e-postası ve kredi kaydı [bölge] sunucusunda. CAD çekirdeği açık kaynak ezdxf (bağımlılık riski 3.13’te).

---

## 7. Fayda / maliyet (3.19) — kısa hesap iskeleti

Müşteri faydası (örnek, kendi birimlerinizle doldurun):

- Manuel duvar metrajı: [X] saat × [Y] TL/saat = [A] TL/proje  
- Yazılım ile aynı iş: [Z] saat + lisans payı [L] = [B] TL/proje  
- Net fayda: [A − B] (pozitif kalmalı)

İşletme maliyeti (36 ay): talep edilen destek / 0,80 + KDV ve destek dışı giderler = toplam nakit ihtiyacı. Geri ödeme, program bitiminden sonra başlar (çağrı metnine göre faizsiz). 36. ay gelir varsayımı: [N] müşteri × [yıllık lisans]. Geri dönüş süresi 2.10’a bu üç kalemle yazılır. Geliri destek tutarının üzerine şişirmeyin.

---

## 8. İşletme tarihçesi ve tecrübe (2.11) — 3.1, 3.2

Şablonu kendi CV’nizle doldurun; çelişki bırakmayın.

**Faaliyet alanı tecrübesi (NACE 62 için yazılım):** Girişimci, Duvar Metraj Pro’nun çalışan sürümünü geliştirmiştir: DXF çözümleme, oturum/kredi, Excel çıktı, iOS/Android kabuk. Kanıt: canlı URL, mağaza paketi, kaynak depo, ekran görüntüleri (ek). 1584100 dosyasında kurul **3.2’yi dönem ortalamasının üstünde** vermişti; aynı kanıtı bu ürün dosyasında “proje konusu = metraj yazılımı, bunu zaten işletiyorum” diye açık yazın. 1515866’da 3.2 düşmüştü — konu tecrübesi gizlenmiş veya yalnızca mimarlık CV’si bırakılmış demektir.

**Proje konusu tecrübesi:** (1) çalışan yazılım ürünü ve yazılım şirketi işletmesi; (2) [mimarlık diploması / şantiye-ofis metraj deneyimi — yıllar, işler]. İkincisi birincinin yerine geçmez; metraj kurallarının doğruluğunu taşır.

**Ortak:** Yoksa açık yazın. 3.9’da bilişim personeli planı bu boşluğu kapatır.

---

## 9. Mevcut durum (2.12) ve teknik fizibilite (3.7, 3.8)

**Yapılmış olan (ön araştırma / prototip):**

- DXF okuma (ezdxf), katman süzme, uzunluk, aks ve alan
- İnşaat iş kalemi kataloğu (60+ kalem); otomatik miktar: Bims Blok Duvar (diğerleri proje faaliyetleriyle açılacak)
- Supabase kullanıcı ve kredi
- Capacitor iOS/Android kabuk; App Store kuralları için harici ödeme iOS’ta kapatıldı
- ÇŞB/KİK keşif iş akışı tasarı düzeyinde (bu projenin F4’ü)

**Altyapı:** geliştirici bilgisayarı, Git deposu, Streamlit yayını, Supabase, Apple Developer / Google Play hesabı [var/yok — tarihi yazın], yedekleme [nasıl].

**Personel (3.9):** 36 ay için 1 bilişim personeli (4 yıllık yazılım/bilgisayar/elektronik/endüstri mühendisliği — KOSGEB bilişim personeli tanımı) + girişimci (alan ve ürün yönetimi). İkinci yazılım geliştirici ancak gelir oluşursa öz kaynakladır; bütçeye yedek kalem açmayın.

**Finans (3.10):** [Öz kaynak tutarı], [Findeks / işletme değerlendirme raporu eklendi]. Destek %80 geri ödemeli; %20 + KDV işletmede. Cümle: “Talep edilen [T] TL’nin %20’si olan [T×0,20] TL öz kaynaktan karşılanacaktır; KDV destek dışıdır.”

---

## 10. Faaliyet–zaman planı (3.11) — 12 dönem

Bir dönem = 3 ay. `X` = o dönemde iş var. Tüm satırı 1–12 boyamayın.

| ID | Faaliyet | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F1 | Gereksinim, test DXF seti, sapma yöntemi | X | X |  |  |  |  |  |  |  |  |  |  |
| F2 | DXF motoru: katman, birim, hata mesajı, performans | X | X | X |  |  |  |  |  |  |  |  |  |
| F3 | İnşaat iş kalemi kuralları (≥40 kalem) |  | X | X | X |  |  |  |  |  |  |  |  |
| F4 | ÇŞB poz kataloğu, keşif, KİK KDV hariç özet |  |  | X | X | X |  |  |  |  |  |  |  |
| F5 | Mekanik keşif iskeleti (≥10 kalem) |  |  |  |  | X | X | X |  |  |  |  |  |
| F6 | Elektrik keşif iskeleti (≥10 kalem) |  |  |  |  |  | X | X | X |  |  |  |  |
| F7 | Web ticari sürüm, ödeme/kredi (iOS mağaza kuralına uygun ayrım) |  |  |  | X | X | X |  |  |  |  |  |  |
| F8 | iOS ve Android mağaza sürümü ve inceleme |  |  |  |  | X | X | X |  |  |  |  |  |
| F9 | İşletme hesabı, rol, kota |  |  |  |  |  |  |  | X | X |  |  |  |
| F10 | KVKK, marka, yedekleme, güvenlik testi | X |  |  | X |  |  | X |  |  |  |  |  |
| F11 | Kullanıcı dokümanı, eğitim videosu, fuar/tanıtım |  |  |  |  |  |  |  | X | X | X |  |  |
| F12 | İngilizce arayüz, destek süreci, 36. ay teslim |  |  |  |  |  |  |  |  |  | X | X | X |

Kritik yol: F2 → F3 → F4 → F8. F5/F6, F4’ten sonra başlar (keşif veri modeli oturmadan disiplin açılmasın).

---

## 11. Gider–faaliyet ilişkisi (3.12)

Tutarları piyasa araştırmasıyla doldurun (proforma / web fiyatı; belgeler işletmede saklanır). Destek oranı %80, KDV hariç. Çağrı üst limiti aşmayın.

| Sıra | Gider | Tür | Faaliyet | Görev / teknik özellik | Tahmini bedel (KDV hariç) |
| --- | --- | --- | --- | --- | --- |
| 1 | Yazılım geliştirici (bilişim personeli) | Personel | F2 | 4 yıllık yazılım/bilgisayar mühendisliği; DXF motoru ve keşif | [aylık × 36] |
| 2 | Bulut sunucu / veri tabanı | Yazılım | F7 | Uygulama yayını, yedekleme, [bölge] | [yıllık × 3] |
| 3 | Geliştirici hesapları (Apple, Google) | Yazılım | F8 | Mağaza yayını | [adet] |
| 4 | Güvenlik / sızma testi | Hizmet — test | F10 | BT güvenlik değerlendirmesi, akredite lab veya TSE onaylı | [adet] |
| 5 | Marka vekili + TÜRKPATENT | Sınai mülkiyet | F10 | MetrajPro / Duvar Metraj Pro | [adet] |
| 6 | KVKK danışmanlığı | Hizmet — danışmanlık | F10 | Aydınlatma, silme, işleme envanteri | [adet] |
| 7 | Tanıtım (sektör fuarı veya dijital) | Hizmet — pazarlama | F11 | İnşaat/yazılım fuarı veya sınırlı reklam | [adet] |
| 8 | Eğitim / yönderlik (yazılım mimarisi) | Hizmet — eğitim | F2 | Üniversite TTO veya uygun hizmet sağlayıcı | [gün] |

Yazmayın: genel amaçlı dizüstü (ancak makine-teçhizat kaleminde asgari özellik ve F2 ilişkisi netse), ilişkisiz mobilya, “muhtelif yazılım 500.000 TL”.

---

## 12. Riskler, tedbirler, varsayımlar (2.17 / 3.13)

| Risk | Etki | Tedbir |
| --- | --- | --- |
| Farklı CAD programlarından DXF çeşitliliği, boş katman | Metraj 0 veya sapma | F1 test seti (en az 20 dosya); katman adı ipucu; birim seçimi; sapma raporu eşik üstünde uyarı |
| Tek kişiye bağımlılık | Gecikme | Bilişim personeli F2’den; depo ve belgelenmiş kurallar |
| iOS inceleme reddi (web kabuğu / ödeme) | Mağaza yok | Harici ödeme iOS’ta kapalı; native yenileme/paylaşım mevcut; web kanalı yedek |
| ÇŞB fiyat listesi yılı değişir | Keşif güncelliği | Katalog yıl alanı; F4’te yıl seçimi |
| ezdxf / açık kaynak lisans veya kırılma | Motor durur | Sürüm sabitleme; F2’de soyutlama katmanı |
| Müşteri kazanımı yavaş | 3.14 ve geri ödeme | F11 erken; ücretsiz analiz kotası ile ücretli keşif ayrımı |
| Personel bulunamaması | F2 gecikir | İlan + stajyer yedek değil, bilişim mezunu ilanı; gecikmede F5/F6 sağa kayar (revizyon) |
| Kredi geri ödeme | 3.10 | Öz kaynak tamponu; gelir hedefi H8 muhafazakâr |

Varsayım: NACE 62 aktif kalır; ileri girişimci eğitimi tamamdır; kuruluş +3 yıl penceresi sonraki çağrıda açıktır.

---

## 13. Sürdürülebilirlik (2.20 / 3.14)

Proje bitince ürün lisans/analiz paketi ile satılmaya devam eder. Güncelleme: ÇŞB yılı, DXF hata düzeltmeleri. Destek: e-posta + uygulama içi hata kaydı. Altyapı maliyeti lisans gelirinden. Girişimci alan uzmanı olarak kalır; bilişim personeli ürün bakımını devralır. 36. ayda müşteri yoksa web ücretsiz kotası + ofis hizmeti (metraj danışmanlığı) yedek gelir olarak yazılabilir; bunu ana plan gibi şişirmeyin.

---

## 14. Video senaryosu (4.2) — 7 dakika

Zorunlu üç blok. Tek çekim veya üç klip birleştirme. Yüz görünür, ses net, logo/tabela varsa ilk 10 saniye.

**0:00–0:20 İşyeri.** Kapı/tabela veya çalışma odası panoraması. “Fi-le Mimarlık & Yazılım, [ilçe].”

**0:20–2:30 Sunum (kamera, slayt en fazla 4 sayfa).**

1. Sorun: DXF’ten duvar metrajı elle yapılıyor.  
2. Amaç: katmandan aks ve alan, sonra keşif.  
3. 36 ay hedefleri: H1–H5 tek slayt (sayılarla).  
4. Ne isteniyor: bilişim personeli + yazılım/hizmet kalemleri, faaliyet ID’leriyle.

**2:30–6:00 Hizmet sunumu (ekran kaydı + ses).**

1. Giriş (e-posta).  
2. DXF yükle, katman, kat yüksekliği, birim.  
3. Analiz: plan görseli, aks m, alan m², Excel.  
4. YAPI İŞLERİ İNŞAAT: Bims satırı (çalışan kural). “Diğer kalemler F3 ile açılacak” deyin; boş sekmeyi “bitmiş ürün” diye göstermeyin.  
5. Mobil kabuk: aynı URL’nin telefonda açıldığını 15 sn.

**6:00–7:00 Kapanış.** Konum, ekip (siz + alınacak mühendis), “jüriye gidersem canlı demo.” İşyeri geniş planı tekrar.

Yapmayın: stok görüntü, başka firmanın şantiyesi, 10 dakikayı aşmak, mekanik “yakında” ekranını ürün diye sunmak, müzik altında okunmayan slayt.

---

## 15. Jüriye kalırsanız — 5 dakikalık sözlü iskelet

Kurul sizi jüriye seçerse (ülke 1.000 / il 6) fiziki sunum vardır. Sıra:

1. 30 sn: kimsiniz, NACE 62, prototip canlı.  
2. 60 sn: sorun ve demo (telefonda kayıtlı DXF).  
3. 60 sn: 36 ay yol (F2–F4–F8).  
4. 45 sn: giderler neden bu faaliyetlere bağlı.  
5. 45 sn: geri ödeme ve ilk müşteri kanalı.  
6. Kalan: soru.

Ezber slogan yok. Kurulu düşüren 20 maddeyi jüri aynı formun kuzeniyle tekrar sorar.

---

## 16. Başvuru öncesi kontrol listesi

- [ ] KOSGEB sistemindeki **sayısal kurul puanı** 1515866 ve 1584100 için ayrı okundu
- [ ] Sonraki çağrıda **tek** ürün dosyası; 1584100 kapasite çerçevesi tekrar edilmedi  
- [ ] Kuruluş tarihi + 3 yıl sonraki çağrıda hâlâ açık  
- [ ] NACE 62 (veya 61/63/72) işletme beyanında seçili ve proje metniyle aynı  
- [ ] İleri girişimci eğitimi belgesi  
- [ ] Findeks / işletme değerlendirme raporu PDF  
- [ ] CV: yazılım ürün kanıtı + mimarlık alan bilgisi, çelişkisiz  
- [ ] 1.2.4 beklenen sonuçlar = bu paketteki 8 satır  
- [ ] 12 dönem planda her faaliyet en fazla 3–4 dönem  
- [ ] Her giderin tek faaliyet ID’si var  
- [ ] Risk tablosunda tedbir var  
- [ ] Video ≤10 dk, üç unsur, çalışan DXF akışı  
- [ ] 4.1: marka / TGB / TEKMER / rozet — yoksa “yok”, varmış gibi işaretlenmedi  
- [ ] Canlı URL ve ekran görüntüleri ek  
- [ ] Köşeli parantezler dolduruldu; uydurma ciro yok
