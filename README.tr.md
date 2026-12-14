# YerelLint

JSON çeviri dosyalarını çevrim dışı denetleyen Python komut satırı aracı. Çalışma sırasında internet bağlantısı, API anahtarı veya üçüncü taraf kütüphane gerektirmez.

## Kullanım

Python 3.9 veya üzeri ile proje klasöründe:

```sh
python -m yerellint examples/en.json examples/tr.json
python -m yerellint examples/en.json examples/tr.json --format json --strict
python -m unittest discover -s tests -v
```

Eksik çeviri anahtarlarını, boş çevirileri, hatalı değer türlerini, `{name}` biçimli değişken uyuşmazlıklarını, Unicode sorunlarını ve gereksiz boşlukları raporlar. Dosyaları değiştirmez. Çıkış kodları: 0 başarılı; 1 denetim hatası (strict modunda uyarı da); 2 girdi hatası.

İlk prototip sürümü; gerçek kullanım istatistikleri henüz yoktur. ICU, diziler, otomatik çeviri ve tüm karakter bozulması türlerini desteklemez. İngilizce README ayrıntılı sınırları açıklar.
