# کیت کوردیکردنی یارییەکان — Kurdish Game Localization Kit

ئەم کیتە ئەو هەموو ئامراز و ڕێنماییانە لەخۆدەگرێت کە بۆ **کوردیکردنی Phantom Blade Zero** بەکارهێنران، بە شێوەیەک کە بۆ هەر یارییەکی تر (بە تایبەتی یارییەکانی Unreal Engine) دووبارە بەکاربهێنرێن.

---

## ٠. پێویستییەکان

| شت | شوێن / تێبینی |
|---|---|
| Python 3.11 (64-bit) | لەم پرۆژەیەدا: `%TEMP%\opencode\py\python\python.exe` |
| `repak.exe` | لەم کیتەدا: `tools\repak.exe` |
| `csc.exe` | `C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe` |
| فۆنتی ڕەبار | `C:\Windows\Fonts\Rabar_C.ttf` (ناوی ناوەکی: `Rabar_015` = قەبارە ١٥) |
| 7-Zip / WinRAR | بۆ دەرهێنانی ئینستۆلەری یاری |

> **تێبینی:** فۆنتی `Rabar_C.ttf` دەبێت لە سیستەمدا دابنرێت. ئەگەر نەبوو، لە ئەرشیڤی فۆنتەکانی کوردی دایبگرە.

---

## ١. دۆزینەوەی جۆری یاری

سەیری فۆڵدەری یاری بکە:

```
<Game>\Project<Name>\Content\Paks\        → Unreal Engine 4/5
   ├─ *.pak                → pak خاو (legacy)
   ├─ *.utoc + *.ucas      → IoStore (UE5)
   └─ ~mods\               → فۆڵدەری مۆد
```

- **UE4** → تەنها `.pak`
- **UE5** → `.utoc` + `.ucas` (+ ڕەنگە `.pak`یش)
- ئەگەر یاری **Unity** بێت، ئەم کیتە ناگونجێت (ئامرازی جیاواز دەوێت).

---

## ٢. دەرهێنانی پاک

```powershell
# pak خاو
repak.exe unpack Game.pak -o extracted

# ئەگەر پاکەکە AES-ی هەیە:
repak.exe --aes-key <64 hex> unpack Game.pak -o extracted
```

**دۆزینەوەی کلیلی AES:** لە فایلی `.exe` ی یاری یان لە `Engine\Binaries\...\*.dll` بگەڕێ بۆ ٦٤ نووسەی hex. لەم یارییەدا کلیلەکە:
`4bc8a51e5381325073f2bc7d4e3089cd557c4e9b7d453901c2c795518867e01d`

---

## ٣. دۆزینەوەی فایلی وەرگێڕان (locres)

بگەڕێ بۆ:

```
<Game>\Content\Localization\Game\<culture>\Game.locres
```

- ناوی کولتوور وەک `en`, `ar-MA`, `zh-Hans` دەبێت.
- **هەر کولتوورێک هەڵبژێرە** کە یارییەکە پشتگیری دەکات و دەتەوێت شوێنی بگرێتەوە (لەم یارییەدا `ar-MA` هەڵبژێردرا چونکە فۆنتی RTL و ڕێکخستنی ڕاست‌بۆ‌چەپ ئامادەبوو).

---

## ٤. پارسکردنی locres بۆ JSON

```powershell
python scripts\parse_locres.py Game.locres locres_ar.json
```

ئەنجام: لیستێک لە ئێنتڕیەکان بەم شێوەیە:

```json
{ "namespace": "...", "key": "UI_StartMenu_02", "value": "متابعة اللعبة", "key_hash": ..., "source_hash": ... }
```

---

## ٥. وەرگێڕان (ar → ckb)

`scripts\translate_fast.py` دەستکاری بکە (ڕێگای `IN`/`OUT`) و بیخەڕێ:

```powershell
python scripts\translate_fast.py
```

- وەرگێڕان بە **Google Translate** (`clients5.google.com/translate_a/t`) دەکات.
- هەموو تاگەکان (`<Blue>`, `{0}`, `%s`, `\n`) دەپارێزێت.
- ئەنجام: `locres_ckb.json` + `translation_review.csv`
- پێشکەوتن هەڵدەگیرێت؛ ئەگەر پچڕا، دووبارە بەردەوام دەبێت.

---

## ٦. چاککردنی تاگەکان

```powershell
python scripts\fix_tags.py
```

- تاگەکان دەگەڕێنێتەوە بە پێی شوێنی سەرەکی (positional restore).
- ئەگەر تاگێک لەدەست چوو، دەقەکە دووبارە وەردەگێڕێت.
- ئەنجام: `locres_ckb_fixed.json`

---

## ٧. پشکنین

```powershell
python scripts\validate_ckb.py
```

دەبێت ئەمانە صفر بن:
- `missing translations` = 0
- `placeholder mismatches` = 0
- تێکەڵبوونی نووسەی عەرەبی/ئینگلیزی لە دەق

---

## ٨. دروستکردنی locres ی نوێ

```powershell
python scripts\build_locres.py locres_ckb_fixed.json Game_ckb.locres Game_ar.locres value_ckb
```

- `Game_ar.locres` = فایلی سەرەکی (بۆ وەرگرتنی magic).
- پشکنین:

```powershell
python scripts\verify_locres.py Game_ar.locres Game_ckb.locres
```

دەبێت `keys equal: True` و `value diffs: 0` بێت.

---

## ٩. فۆنت (ufont)

فۆرماتی `.ufont`:

```
int32 ttf_size | TTF bytes | 4 zero bytes
```

```powershell
python scripts\make_fonts.py
```

> لە سکریپتەکەدا `SRC` (فۆڵدەری پاکی دەرهێنراو) و `DST` (فۆڵدەری build) دەستکاری بکە.
> هەموو `.ufont`ەکان بە `Rabar_C.ttf` جێگۆڕکێ دەکرێن.

پشکنینی glyph coverage:

```powershell
python scripts\font_scan.py <pak_dir>
```

---

## ١٠. پاککردنەوە (repak)

```powershell
repak.exe pack build out.pak --version V11 -p <path-hash-seed>
```

- `--version` دەبێت لەگەڵ پاکی ڕەسەن بگونجێت (`repak info` پیشانی دەدات).
- `-p` = seed (دەیەیی!). بۆ گۆڕینی hex بۆ دەیەیی:
  ```powershell
  [Convert]::ToInt64("4171F376",16)
  ```
- پشکنین:
  ```powershell
  repak.exe info out.pak
  repak.exe unpack out.pak -o verify
  ```

> **گرنگ:** ناوی پاکەکە بە `zzz_` دەستپێبکە (بۆ ئەوەی دوای پاکەکانی تر باربکرێت) و لە `~mods` دایبنێ.

---

## ١١. ناوی زمان لە لیستی زمانەکان

لەم یارییەدا ناوی زمان لە `version.dll` دا بوو (نووسەی wide):

```
RVA 0x11540: \u200eالعربية
```

- بگەڕێ بۆ نووسەی wide (`utf-16-le`) لە DLL.
- دەقەکە بگۆڕە بۆ `\u200eکوردی (سۆرانی)`.
- ئەگەر درێژی دەقەکە گۆڕا، پێویستە `.rdata` VirtualSize و `lea` displacement چاک بکرێت (سکریپتی `patch_dll2.py`).

---

## ١٢. ئینستۆلەر (.exe)

`installer\Installer.cs` = ئینستۆلەری WinForms (C#) کە:
- پاکەکە + DLL وەک `payload.zip` لە خۆی دەگرێت
- فۆڵدەری یاری خۆکار دەدۆزێتەوە
- باکئەپ دەگرێت
- progress bar و دوگمەی گەڕاندنەوە (uninstall) هەیە

دروستکردن:

```powershell
csc.exe /nologo /target:winexe /out:Installer.exe `
  /win32icon:installer\app.ico `
  /r:System.IO.Compression.dll /r:System.IO.Compression.FileSystem.dll `
  /resource:payload.zip,payload.zip `
  /resource:C:\Windows\Fonts\Rabar_C.ttf,Rabar.ttf `
  installer\Installer.cs
```

دروستکردنی payload:

```powershell
python scripts\mkpayload.py
```

---

## ١٣. تاقیکردنەوە

- یاری بە **پەنجەرەیی ١٢٨٠×٧٢٠** دەستپێبکە (`FullscreenMode=2` لە `GameUserSettings.ini`) — fullscreen تەنها فوکەس لەدەست دەدات.
- سکرینشۆت:
  ```powershell
  powershell -File automation\shot.ps1 out.png
  ```
- کلیک:
  ```powershell
  powershell -File automation\click.ps1 -x 1309 -y 682
  ```
- دوای تاقیکردنەوە، ڕێکخستنی شاشە بگەڕێنەوە:
  ```ini
  ResolutionSizeX=1920
  ResolutionSizeY=1080
  FullscreenMode=1
  ```

---

## ١٤. خاڵە گرنگەکان (هەڵە باوەکان)

1. **هەڵەی وەرگێڕانی گووگڵ:** دەستەواژە ئاینییەکان (وەک «التنظيم» = ڕێکخراو) بە «داعش» وەرگێڕدران. دەقەکان بەدەست پشکنین بکە.
2. **بۆشایی لە نێوان تاگەکان:** دوای چاککردنی تاگ، دەبێت بۆشاییەکان بپشکنرێن (`spacetags.py`).
3. **جێگۆڕکێی فۆنت:** هەموو `.ufont`ەکان بگۆڕە، نەک تەنها یەکێک.
4. **پاکی کۆن:** دوای گۆڕینی دەق، پاکەکە دووبارە بکە و پێش تاقیکردنەوە دایمەزرێنە.
5. **DLLی proxy:** دەبێت `version.dll.before-kurdish` (باکئەپ) لەگەڵدا بێت، ئەگەر نا یاری دەستپێناکات.
6. **مەودای دەق (overflow):** کوردی زۆرجار درێژترە لە عەرەبی؛ لە مێنیوەکاندا تاقی بکەرەوە.

---

## ١٥. ئەوەی ناتوانرێت بگۆڕدرێت (بەبێ ئامرازی قووڵ)

ئەگەر دەقێک لە **ئەسێتی بنەڕەتی یاری** (uasset) دا جێگیر بێت (نەک لە locres)، وەک کرێدیتی «تعریب إنما»، دەستکاریکردنی پێویستی بە:
- `retoc` (بۆ IoStore) یان `FModel` / `UEViewer`
- دەرهێنانی `.uasset` → گۆڕینی FString → دووبارە پاککردنەوە

لەم پرۆژەیەدا نەکرا چونکە `retoc` نەیتوانی containerی بنەڕەت بخوێنێتەوە.

---

## پێکهاتەی کیت

```
KurdishGameKit\
├─ README.md              ← ئەم فایلە
├─ PROMPT.md              ← چۆن داوای بکەیت
├─ scripts\
│  ├─ parse_locres.py     ← locres → JSON
│  ├─ translate_fast.py   ← وەرگێڕانی Google (ar→ckb)
│  ├─ fix_tags.py         ← چاککردنی تاگ
│  ├─ validate_ckb.py     ← پشکنین
│  ├─ build_locres.py     ← JSON → locres
│  ├─ verify_locres.py    ← پشکنینی locres
│  ├─ make_fonts.py       ← جێگۆڕکێی فۆنت
│  ├─ font_scan.py        ← پشکنینی glyph
│  ├─ patch_strings.py    ← چاککردنی دەقی دیاریکراو
│  ├─ patch_dll2.py       ← ناوی زمان لە DLL
│  └─ mkpayload.py        ← دروستکردنی payload.zip
├─ tools\repak.exe
├─ installer\Installer.cs, app.ico, genlogo.cs
└─ automation\shot.ps1, click.ps1, uiainspect.ps1, game_ctl.ps1
```
