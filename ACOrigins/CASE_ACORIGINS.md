# حاڵەت: Assassin's Creed Origins — لێکۆڵینەوە بۆ کوردیکردن (سۆرانی)

> ئەم فایلە تۆماری ئەوەیە کە تا ئێستا لەسەر یاریی `Assassin's Creed Origins` (DODI Repack + CODEX) دۆزراوەتەوە.
> هێشتا وەرگێڕانەکە نەکراوە — ئەمە تەنها قۆناغی لێکۆڵینەوەی تەکنیکییە.

## ١. زانیارییەکانی یاری

| شت | بەها |
|---|---|
| فۆڵدەر | `C:\Program Files (x86)\DODI-Repacks\Assassins Creed Origins` |
| موتور | AnvilNext 2.0 (نەک Unreal — کیتەکەی PBZ ناگونجێت) |
| فایلی سەرەکی | `ACOrigins.exe` (79 MB) / `ACOrigins.exe.orig` (177 MB) |
| زمان لە CODEX.ini | `Language=en-US` |
| فایلی زمان | `localization.lang` (٢٣ بایت، باینەری) |
| فایلی دەق | `DataPC.forge` (٢٧٣ MB) + `DataPC_22_dlc_patch_01.forge` + `dlc_22`, `dlc_26`, `dlc_30` |

## ٢. شوێنی دەق (Localization)

لە ناو `.forge`ەکاندا، ئێنتڕییەکانی ناوی `LocalizationPackage_*` هەن.
لە `DataPC.forge` دا ٣٤ پاکەتی زمان هەن:

- **بازەکان (UI)**: `English`, `French`, `Italian`, `German`, `Spanish(Spain)`, `Spanish(Mexico)`, `Brazil`, `Russian`, `Polish`, `Czech`, `Dutch`, `Korean`, `Japanese`, `Chinese(Trad)`, `Chinese(Simp)`, `LocTest`
- **ژێرنووس (Subtitles)**: هەمان زمانەکان + `Arabic_Subtitles` (٣٧٣٬١٢٠ بایت)
- **عەرەبی**: `LocalizationPackage_Arabic` تەنها **٦١٥ بایت**ە (ستەب/تاڵ) — واتە یاری بە وەشانی ئینگلیزی هیچ فۆنت و دەقی عەرەبی تێدا نییە.
- **کوردی**: هیچ پاکەتێکی کوردی بوونی نییە.

پاکەتەکانی تر (DLC): `DLC22-30_LocalizationPackage_*`، `DLC26_LocalizationPackage_*` لە `dlc_22`, `dlc_26`, `dlc_30`.

## ٣. فۆرماتی `.forge` (دۆزراوەتەوە و کاردەکات)

- magic: `scimitar` (٨ بایت) + version=28 + offset بۆ DataHeader1
- DataHeader1 (44 بایت): `num_entries`, ..., `offset_to_data` (offset 36)
- DataHeader2 (48 بایت) لە `offset_to_data`: `index_count`, `off_idx`, `off_next`, `off_names`, ...
- IndexTable: ٢٠ بایت/ئێنتڕی — `offset(u64)`, `fid(u64)`, `size(u32)`
- NameTable: ١٩٢ بایت/ئێنتڕی — `rawsize(u32)`, `fid(u64)`, `unk`, `resid(u32)`, ... `name(char[128])`, ...
- ئێنتڕییەکان بە شێوەی offset ڕیزکراون و بێ بۆشایی (gap=0)ن.
- پارسەری کارکەر: `ACOrigins/forge.py` (لە Blacksmith ـەوە: `theawesomecoder61/Blacksmith`)

## ٤. فۆرماتی `LocalizationPackage` (بەشێکی دۆزراوەتەوە)

نموونەی `LocalizationPackage_Arabic` (٦١٥ بایت):

```
0x00  magic 33 aa fb 57 99 fa 04 10  (+ 7 بایت)
0x2f  magic دووبارە
0x3e  fields: 1, 0x219, 0x219, 0xfd323c0d, 0x6e3c9c6f, 0x1f2
0x4e  type = 0x6E3C9C6F  (LOCALIZATION_PACKAGE)
0x52  S1 (قەبارەی subheader+payload)
0x56  name_len (ژمارەی پیتەکان، بێ NUL)
0x5a  name + '\0'
      subheader ٤١ بایت: 01 | ID(u32) | 0 | type | 0 | count | 0 | 0x00 00 00 f8 | 0 | checksum 0xB58983D2 | S0
      payload (S0 بایت)
```

- `S1 = S0 + 41` هەمیشە.
- کاتێک `S0 == ئەو بایتانەی کە ماون` → payload **ڕاستەوخۆ (uncompressed)** هەڵگیراوە
  (عەرەبی، عەرەبی_ژێرنووس، ئیسپانی، کۆری، ئیتالی، ڕووسی، چیکی، هۆڵەندی، بەرازیلی ...).
- کاتێک `S0 > ئەو بایتانەی کە ماون` → payload **پەستاندراوە** (English: 282,449 → 284,808؟ / French: 272,098 → 319,574 / Russian: 265,025 → 308,695 ...).

## ٥. پەستان (Compression) — هێشتا نەدۆزراوەتەوە ⚠️

- لە `ACOrigins.exe` دا جدوەلی کۆمپرێسەرەکان هەیە:
  `LZOPRO_LZO1X_W03_15`, `LZO1X_999`, `LZO2A`, `LZ4`, `LZ4_HC`, `KRAKEN_SUPERFAST/OPT3`, `MERMAID_SUPERFAST/OPT3`, `SELKIE_VERYFAST/OPT3`
- فەنکشنەکانی decompress: `0x14089b310` (LZ4/LZO2A → `0x1407eabd0` = LZ4_decompress_safe) و `0x14089c5d0` (Oodle `oo2core_4_win64.dll` → `OodleLZ_Decompress`).
- تاقیکراوە و سەرکەوتوو نەبووە:
  - LZ4 block (brute-force لە 0xa0..0x3000)
  - LZO1X (`lzo1x_decompress_safe` لە 0xa0..0x300)
  - OodleLZ_Decompress ڕاستەوخۆ لەسەر offsetەکانی 0xa8..0xc0
- payload ی ئینگلیزی لە 0xb0 دەست پێدەکات: `2e 00 00 00 73 00 00 00 36 01 ef 00 ...`
- payload ی عەرەبی_ژێرنووس (uncompressed) لە 0xb9: `2e 00 00 06 2a 00 00 00 21 00 00 00 2d 00 64 06 4a ...`
  (پیتە عەرەبییەکان `06 XX` و ژمارە/کۆنتڕۆڵەکان `XX 00` — پێکهاتەی تایبەت، هێشتا نەشکێنراوە)

## ٥.١ زیاتر لەسەر فۆرماتی payload (دۆزراوە لە ١٥/١٢)

- `LocalizationPackage` بە شێوەی **schema-based / bit-packed** هەڵگیراوە (لە exe دا دەستنیشانکەرەکانی类型 دەبینرێن، بۆ نموونە `0x160000d28389b5` = magic ی `b5 89 83 d2`).
- دوای ناوی پاکەت، subheader ی ٤١ بایتی هەیە:
  `01 | ID(u32) | 0 | type 6e3c9c6f | flag(u32) | count(u32) | 0 | 0x000000f8 | 0 | b5 89 83 d2 | S0(u32)`
  (بۆ هەندێک پاکەت کورتترە — ئەمەش بەهۆی bit-packing ـەوەیە).
- payload ەکان **هەموویان کۆدکراون** (تەنانەت ئەوانەی "uncompressed" وا دیارن): دەق وەک کۆدی ١٦ بیتی/بایت هەڵگیراوە، نەک UTF-16 ی ڕاستەوخۆ.
  - Arabic (٦١٥ بایت): خشتەی پیتەکان `( ) ا ر ي م ت ة د ...` بە شێوەی `06 XX 00 00`.
  - Korean / Russian / English: هەمان شێواز بە پیتەکانی خۆیان (Hangul بە `AC XX`، سیریلیک، ...).
- تاقیکردنەوەی decompress:
  - `OodleLZ_Decompress` (`oo2core_4_win64.dll`) — تەنها کۆپیی خاو دەداتەوە (واتە stream ـەکە Oodle نییە).
  - LZ4 / LZO1X / zlib(deflate) — هیچیان.
- فەنکشنەکانی decompress لە exe دا: `0x1407eabd0` (LZ4_decompress_safe)، `0x14089c5d0` (Oodle wrapper)، `0x14089b310` (LZ4/LZO2A wrapper).
- جدوەلی کۆمپرێسەرەکان لە exe دا: `0x143c159a0..0x143c15b80` (LZO1X, LZO2A, LZ4, LZ4_HC, KRAKEN/MERMAID/SELKIE).

## ٦. ئەوەی ماوە (ڕێگای تەواوکردن)

1. **شکاندنی فۆرماتی payload** (پەستان یان کۆدکردنی تایبەت) — گرنگترین بلۆکەر.
2. دەرهێنانی دەقی ئینگلیزی (UI + Subtitles + DLC) بۆ JSON/CSV.
3. وەرگێڕان en → ckb (Google Translate یان API).
4. دووبارە کۆدکردن + نووسینەوە لە `.forge` (چێکسم، جدوەلی index/name، offsetەکان) یان دروستکردنی patch forge.
5. **فۆنت**: یاری فۆنتی عەرەبی/کوردی لەخۆنەگرتووە (پاکەتی عەرەبی ستەبە) → دەبێت فۆنت زیاد بکرێت (پیتەکانی ڕ ڵ ۆ ێ ژ چ پ گ ڤ).
6. **RTL / shaping**: یاری بۆ عەرەبی ئامادەکراو نییە؛ دەبێت تاقی بکرێتەوە.
7. تاقیکردنەوە لە یاری (پەنجەرەیی، سکرینشۆت).

## ٧. فایلەکانی ئەم فۆڵدەرە

| فایل | ناوەڕۆک |
|---|---|
| `forge.py` | پارسەری `.forge` (لیستکردن + خوێندنەوەی ئێنتڕی) |
| `oodle_try.py` | تاقیکردنەوەی OodleLZ_Decompress لەسەر offset/قەبارەی دیاریکراو |
| `eng_pkg.bin` / `ar_pkg.bin` | دەرەوەی خاو ی `LocalizationPackage_English` و `_Arabic` |
| `LocalizationPackage_Arabic_Subtitles.bin` | دەرەوەی خاو ی ژێرنووسە عەرەبییەکان |
| `lzo2_64.dll` | DLL ی LZO بۆ تاقیکردنەوە (لە Blacksmith) |
| `ref/` | سەرچاوەی C# ی Blacksmith (Forge.cs, Origins.cs, ...) |
