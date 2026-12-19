<div align="center">

<img src="docs/icon.png" alt="GestaltEdit uygulama simgesi" width="128" height="128">

# GestaltEdit

**Doğrudan iPhone ve iPad üzerinde çalışan bir MobileGestalt aracı**

<a href="https://trendshift.io/repositories/128548?utm_source=trendshift-badge&amp;utm_medium=badge&amp;utm_campaign=badge-trendshift-128548" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/trendshift/repositories/128548/daily?language=Swift" alt="frs0n%2FGestaltEdit | Trendshift" width="250" height="55"/></a>
<a href="https://trendshift.io/repositories/128548?utm_source=trendshift-badge&amp;utm_medium=badge&amp;utm_campaign=badge-trendshift-128548" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/trendshift/repositories/128548/weekly?language=Swift" alt="frs0n%2FGestaltEdit | Trendshift" width="250" height="55"/></a>

<p>
  <a href="https://github.com/frs0n/GestaltEdit/releases/latest"><img src="https://img.shields.io/github/v/release/frs0n/GestaltEdit?style=flat-square&label=s%C3%BCr%C3%BCm&color=6E56CF" alt="En son sürüm"></a>
  <a href="https://github.com/frs0n/GestaltEdit/releases"><img src="https://img.shields.io/github/downloads/frs0n/GestaltEdit/total?style=flat-square&label=indirme&color=6E56CF" alt="İndirmeler"></a>
  <a href="https://github.com/frs0n/GestaltEdit/stargazers"><img src="https://img.shields.io/github/stars/frs0n/GestaltEdit?style=flat-square&color=6E56CF" alt="Yıldızlar"></a>
  <img src="https://img.shields.io/badge/iOS%20%7C%20iPadOS-27-000000?style=flat-square&logo=apple&logoColor=white" alt="Platform">
  <a href="LICENSE"><img src="https://img.shields.io/badge/lisans-GPL--3.0--veya--sonras%C4%B1-6E56CF?style=flat-square" alt="GPL-3.0-veya-sonrası"></a>
</p>

<a href="https://github.com/frs0n/GestaltEdit/releases/latest"><b>IPA İndir</b></a> ·
<a href="#gereksinimler">Gereksinimler</a> ·
<a href="#kurulum">Kurulum</a> ·
<a href="README.md">English</a> ·
<a href="README.zh-CN.md">简体中文</a>

</div>

`com.apple.MobileGestalt.plist` dosyasını cihaz üzerinde düzenleyin. Özellik ön ayarları, tam alan düzenleyici ve yedekleme/geri yükleme.

## Özellikler

- **Ön ayarlar** — Siri AI, Dinamik Ada, ekran, iPad özellikleri ve daha fazlasını yapılandırın.
- **Alan düzenleyici** — MobileGestalt anahtarlarını doğrudan arayın ve düzenleyin.
- **Yedekler** — Ayrıntılı öncesi/sonrası değişikliklerle otomatik yedekleme.

## Gereksinimler

- iOS / iPadOS 27.0 veya sonrası
- Geliştirici Modu etkin
- [iLoader](https://github.com/nab138/iloader) gibi bir imzalama aracı

## Kurulum

1. [Sürümler](https://github.com/frs0n/GestaltEdit/releases/latest) sayfasından `GestaltEdit.ipa` dosyasını indirin.
2. [iLoader](https://iloader.app/) uygulamasını kurun, cihazınızı bağlayın ve Apple ID'nizle giriş yapın (yalnızca yerel imzalama için kullanılır).
3. İmzalamak ve yüklemek için IPA'yı içe aktarın, ardından Ayarlar → Genel → VPN ve Cihaz Yönetimi bölümünden sertifikaya güvenin.

## Apple Watch

watchOS 26 desteklenmiyor.

Araçlar sekmesinin üstündeki cihaz bağlantısı satırını genişletin ve iPhone'unuzla eşleşmiş etkin Apple Watch'u seçin.

Apple Watch desteği için [WatchBridge](https://github.com/AdminZachary/WatchBridge) ile imzalamanızı öneririz. Bu topluluk aracı Geliştirici Modu'nu etkinleştirebilir ve hem iPhone uygulamasını hem de Watch uygulamasını içeren bir IPA yükleyebilir. Bu projeyle bağlantılı değildir.

## Dil Desteği

GestaltEdit arayüzü İngilizce, Basitleştirilmiş Çince (`zh-Hans`) ve Türkçe (`tr`) dillerinde kullanılabilir. Çevirilerin eksiksiz ve tutarlı olduğunu doğrulamak için:

```sh
python3 Scripts/validate_localizations.py
```

## Katkıda Bulunanlar

- [Nugget](https://github.com/leminlimez/Nugget) — ön ayarlar ve iPadOS desteği
- [worse_query](https://github.com/forcequitOS/worse_query) — dosya erişimi araştırması
- [neospring](https://github.com/rooootdev/neospring) — respring (arayüzü yeniden başlatma) uygulaması

## Lisans

[GNU Genel Kamu Lisansı v3.0 veya sonrası](LICENSE).
