# 📋 Env Diff

İki `.env` dosyası arasındaki farkları gösteren araç: hangi
değişkenler eklendi, hangileri silindi, hangilerinin değeri değişti.
Farklı ortamları (`.env.development` vs `.env.production`) veya bir
geliştiricinin `.env`'ini örnek şablonla (`.env.example`)
karşılaştırmak için kullanışlıdır.

## Özellikler

- 🔵 Sadece bir dosyada bulunan değişkenleri tespit etme
- 🟡 Her iki dosyada da olan ama değeri farklı olan değişkenleri bulma
- 🔒 `--hide-values` ile hassas değerleri maskeleme (örn. terminal
  loglarında veya ekran paylaşımında)
- 🔄 `--json` ile makine-okunabilir çıktı
- 💬 Yorum satırlarını (`#`) ve tırnaklı değerleri doğru işleme
- ✅ CI için uygun exit code (fark varsa 1, yoksa 0)

## Kurulum

Sadece Python standart kütüphanesi kullanılır, kurulum gerekmez.

## Kullanım

```bash
# İki ortam dosyasını karşılaştır
python env_diff.py .env.development .env.production

# Değerleri gizleyerek karşılaştır (paylaşım için güvenli)
python env_diff.py .env .env.example --hide-values

# JSON çıktı (script entegrasyonu için)
python env_diff.py .env.old .env.new --json
```

| Parametre | Açıklama |
|---|---|
| `--hide-values` | Değerleri maskeleyerek göster |
| `--json` | JSON formatında çıktı |

## Örnek çıktı

```
📋 Env Diff: .env.development ↔ .env.production

🔵 Sadece .env.development'da olan değişkenler (1):
  - PORT=3000

🟢 Sadece .env.production'de olan değişkenler (1):
  + REDIS_URL=redis://prod-redis:6379

🟡 Değeri farklı olan değişkenler (3):
  ~ API_KEY: dev_key_12345 → prod_key_67890
  ~ DATABASE_URL: postgres://localhost/dev → postgres://prod.example.com/main
  ~ DEBUG: true → false

✓ Aynı olan değişken sayısı: 0
```

## `--hide-values` maskeleme formatı

Değerin ilk 2 ve son 2 karakteri görünür kalır, ortası `*` ile
değiştirilir (`dev_key_12345` → `de*********45`). 4 karakter veya daha
kısa değerler tamamen maskelenir. Bu, değerin genel "şeklini" (uzunluk,
format ipuçları) korurken gerçek içeriği gizler.

## Lisans

MIT


---

> Made in [discord.gg/codeshare](https://discord.gg/codeshare) · [astra-dev.com.tr](https://astra-dev.com.tr)
