# Gökalp — Oyun Tasarım Belgesi (GDD)

**Version:** 1.0 · **Updated:** 2026-12-06 · [Features](#feature-index) · [Decisions](#decisions) · [Change log](#change-log)

Tek sayfa: oyun bütün olarak. Kurallar önce evrendedir (emreanduv/emreanduv-tamga-yolu `evren/`), bu belge oyuna özgü olanı tutar. Sayılar koddadır; burada yalnız özet.

## Summary
Gökalp göktaşı demirinden kılıcını kuşanıp gök haritasında dünyadan dünyaya atlar. Her dünyanın yerçekimi farklıdır; Erlik'in gölgeleri ve kuyruklu yıldızlar kılıçla parçalanır, 1923 yıldız tozu toplanır.

| | |
|---|---|
| Genre and camera | Retro piksel aksiyon-platform, kılıçla dövüş |
| Audience | Her yaş, gündelik oyuncu; Türkçe + İngilizce |
| Platforms and input | iOS, Android, (Steam, Quest uygun olanlarda) · Klasik kumanda; oyun kolu; WASD/oklar |
| Session | Dünya 5–10 dk |
| Engine | Web (tuval) tek dosya + Capacitor; ayrıca `unity/` ve `unreal/` iskeleti (G115) |
| Scope | Yayında / yayına hazırlanıyor; 1,99 $ (ücretsiz indirme + oyun içinde Tam Sürüm) |
| References | 8 bit aksiyon-platform oyunları |

## Pillars
1. **Her dünya başka yerçekimi.** Zıplama hissi dünyayla değişir; bölüm tasarımı buna göre.
2. **Kılıç yakın, tehlike gerçek.** Yakın dövüş riskli ve ödüllü.
3. **Güvercin anlatır.** Yeni şey ilk görüldüğünde mekanik güvercin ipucu verir.

## Core loop
```
atla → kılıçla temizle → yıldız tozu topla → patron → sonraki dünya
```

## Feature index

| Feature | Status | Scope | Summary | Docs |
|---|---|---|---|---|
| Kılıç dövüşü | implemented | MVP | Gölgeler, kuyruklu yıldızlar | — |
| Değişen yerçekimi | implemented | MVP | Temir Kazık, Ay Dede… | — |
| Yıldız tozu | implemented | MVP | 1923 parça | — |
| Dil sorusu ve rehber | implemented | MVP | İlk açılışta dil; ilk karşılaşmada ipucu kartı; Nasıl Oynanır (Standart 1-2, 9) | — |
| Puan, paylaş, bize yaz, verilerimi sil | implemented | MVP | Test geri bildirim standardı (Standart 3-6) | — |
| Ses koruyucu, ekran uyanık, kayıt eşitleme, bildirim | implemented | MVP | Ortak çekirdek dosyalar (G75, G84, G90, G109) | — |
| Oyun hissi (his.js) | implemented | later | Yumuşak sarsıntı, vuruş duraklaması (G117) | — |

## Decisions

| ID | Date | Decision | Alternatives considered | Why | Affects |
|---|---|---|---|---|---|
| D-001 | 2026-12-06 | Fiyat: ücretsiz indirme + ilk bölüm sonunda oyun içinde tek seferlik Tam Sürüm 1,99 $ | Peşin ücret; reklam | Önce dene, sonra al; reklamsız kalır (Emre, 17 ve 30 Kas 2026) | Tam Sürüm, mağaza |
| D-002 | 2026-12-06 | Mr. Anduv! evreninde yaşar: Türk / Türk-İslam kaynağı, ortak karakterler, 1923 ve imza | Bağımsız tema | Her ürün ötekinin kapısı (EVREN.md) | İçerik, metin, çizim |
| D-003 | 2026-12-06 | Önce evren ve kurallarımız, sonra yardımcılar (ChatGPT, Gemini, gamedev tarifleri) | — | HUKUK.md 15. madde | Bütün işler |

## Open questions
- **Risks:** Test geri bildirimi gelince bu belgede ilgili satır güncellenir.

## Change log
**1.0 (2026-12-06):** ilk tek sayfalık belge, mağaza metni ve koddan (gamedev game-docs, G118).
