<p align="center">
  <img src="monetra/assets/monetra-192.png" alt="Monetra Logo" width="96" height="96" />
</p>

<h1 align="center">Monetra</h1>

<p align="center">
  <strong>Personal banknote and coin collection management, world currency atlas, smart recognition and value analysis for Windows and mobile browsers.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/PySide6-Qt6-41CD52?logo=qt&logoColor=white" alt="PySide6" />
  <img src="https://img.shields.io/badge/ONNX%20Runtime-Local%20OCR-005CED" alt="ONNX Runtime" />
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?logo=windows&logoColor=white" alt="Windows" />
  <img src="https://img.shields.io/badge/Mobile-JavaScript-F7DF1E?logo=javascript&logoColor=black" alt="Mobile" />
  <img src="https://img.shields.io/badge/Version-0.11.0%20dev-F59E0B" alt="Development version" />
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/Dil-Türkçe-E30A17?style=for-the-badge" alt="Türkçe" /></a>
  <a href="README.en.md"><img src="https://img.shields.io/badge/Language-English-2563EB?style=for-the-badge" alt="English" /></a>
</p>

---

## Key Features

- **Collection Management:** Front and back images of banknotes and coins, condition, serial number, acquisition date and personal notes.
- **World Currency Atlas:** Country, series, denomination and historical period information; link collection records to the atlas.
- **Smart Recognition:** Matching suggestions using local OCR and photo similarity; final verification remains the user's responsibility.
- **Value Analysis:** Purchase price, estimated value, valuation history and exchange rate support.
- **Monetra Mobile:** Browser-based mobile collection recording and JSON transfer to the desktop application.
- **Reporting and Backup:** PDF, XLSX and CSV exports; local database and photo archive backups.

---

## Installation & Running

> **Requirements:** Windows, Python 3.12. An internet connection is required for initial installation.

```powershell
git clone https://github.com/mburakharput/Monetra.git
cd Monetra
.\Baslat.bat
```

### Running Tests

```powershell
.\Test-Windows.ps1
```

### Windows Packaging

```powershell
.\Build-Windows.ps1
# With Inno Setup 6.3+ and ISCC.exe on PATH:
.\Build-Windows.ps1 -Installer
```

Outputs are located in the `dist` folder. GitHub Actions is not used.

> **Development status:** Windows packaging and actual phone connectivity have not yet been verified on a device.

---

## Interface Design

[Approved design mockup](docs/approved-interface-reference.png) — this is the target interface design, not a screenshot of the running application.

<p align="center">
  <img src="docs/approved-interface-reference.png" alt="Monetra approved interface design mockup" width="850" />
</p>

---

## Detailed User Guide

- In **Collection** (Koleksiyon), record both sides, additional detail photos, quantity, condition, mint, serial number, acquisition date and notes. A specimen with a serial number is a single item.
- Select a denomination in **Atlas** to link the record. There are 562 records across 88 groups, including Türkiye E1–E9, Azerbaijani manat and qəpik groups, euro area banknotes and coins, historical and current UK banknotes, selections from Australia, the USA, Canada, Japan, Georgia, Armenia, Iran, Iraq, Syria, Bulgaria, Greece, Kazakhstan, Uzbekistan, Turkmenistan, Kyrgyzstan, Tajikistan, Mongolia, Russia and the Soviet Union, as well as the Balkans. These groups do not cover every design and printing variant. External catalog images are not bundled until their licenses have been verified. [Data format](docs/CATALOG.md)
- For **Online Search**, set your own Numista API key in the `NUMISTA_API_KEY` environment variable before launching the application. Do not embed the key in source code. Search terms are sent to Numista. Photos are not transmitted. Results are not automatically added to the local Atlas.
- In **Smart Recognition** (Akıllı Tanıma), select a photo or generate a QR code using the computer's IPv4 address on a private network. The link is valid for five minutes and a single submission. HTTP is not encrypted. Use only on trusted networks. Submitted images remain in the profile's incoming directory. OCR and similarity matching against stored photos run locally. Scores are estimates. Manually verify the year, printing and whether both sides belong to the same physical specimen.
- In **Value Analysis** (Değer Analizi), enter the purchase price and estimated value per item. Enter exchange rates as the TRY equivalent of one foreign currency unit. Choose the currency for totals in Settings. The most recent dated rates are used. European Central Bank rates can be updated manually or automatically once daily at startup. Enter rates manually for currencies not listed. Items with missing rates or values are excluded from totals.
- The **Report** (Rapor) button exports filtered inventory to PDF, XLSX or CSV.
- The **Data Folder** (Veri klasörü) can be changed at first launch or in Settings. A new `MonetraData` folder is created at the selected location. The old collection, backups and pending transfers remain at the previous location. Keep the external drive connected while using the new copy.
- **Backup** (Yedekleme) includes the database and photo archive. Images of deleted records also remain in the personal archive. Pending phone transfers are not backed up. ZIP files are not encrypted. Restore only your own trusted backups. The previous collection is preserved in the backups folder. If automatic backup is enabled, a local copy is created on the first launch of each day.

---

## Monetra Mobile (Monetra Cep)

The `python -m mobile.build` command generates a single-file `Monetra-Cep.html` in the repository root. `mobile/index.html` is the source template. Open the generated file in a browser supporting JavaScript and IndexedDB. No APK installation or server is required. Browser permissions for local files may vary by device.

1. Select a denomination from the Atlas or enter details using **Add** (Ekle). The phone's file picker provides camera or gallery options for both sides. The mobile version stores photos as JPEG files with a maximum long edge of 1800 pixels. Keep original photographs separately. Photo recognition is available on desktop.
2. Use **Transfer → Download all records** (Aktarım → Tüm kayıtları indir) to save the unencrypted JSON backup to a secure location. If the 50 MB or 500-record limit is exceeded, use the **Download** (İndir) option on individual cards. Clearing browser data or moving the HTML file may make records inaccessible.
3. In another copy on your phone, select the backup through **Transfer** (Aktarım). On your computer, open the same file using **Smart Recognition → Import Monetra Mobile file** (Akıllı Tanıma → Monetra Cep dosyasını içe aktar). This adds new records. Existing records with the same ID and subsequent edits are not synchronized. Check records from different years or separate physical specimens individually.

The Atlas status reflects the source verification date at the time the file was generated. Internet access is required to open source links.

---

## Release Notes

### Changes introduced in 0.5.0

On first launch, the v4 collection is migrated to the v5 schema. Create a v4 ZIP backup before upgrading if you need to use the collection again with the previous application. In Backup and Settings, you can edit banknote and coin condition rankings separately. New options can be defined without changing existing conditions. New valuations retain the condition and note at the time of valuation. Historical rows use exchange rates from the valuation date or the last known rates before it; portfolio totals use the latest recorded rates.

In Atlas → Details (Detay), you can exclude a variant from your personal target. Series order is preserved. A denomination is removed from targets only when all its variants are excluded. Where a photo strip is available, it uses the personal preview first, followed by the catalog image. If no image is available, the denomination value is displayed. The Countries screen includes currency periods for Türkiye and Azerbaijan. Allowing phone transfers does not start the server. The server starts when a QR code is generated.

### 0.6.0 · Historical Atlas

In the World Currency Atlas, select a series, enter a historical date in YYYY-MM-DD format and click **View Date** (Tarihe bak). This selection changes only the statuses in the Atlas. The **Today** (Bugün) button returns to the current view. Use **Details** (Detay) to see source discrepancies and issue information. E1–E7 are presented by issue, while E8–E9 are presented by denomination.

Before replacing the mobile file, create a backup from the Transfer section of the old file. Import it through the same section in the new file. Different issues of the same face value are counted as separate variants within the same denomination position.

---

## Important Documents

- [Catalog data format](docs/CATALOG.md)
- [Development notes](docs/ROADMAP.md)
- [Approved interface design](docs/approved-interface-reference.png)

---

<p align="center">
  <strong>Monetra</strong> · <a href="https://github.com/mburakharput/Software-Studio">Software Studio</a>
</p>
