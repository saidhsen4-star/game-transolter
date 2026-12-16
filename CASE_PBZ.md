# حاڵەت: Phantom Blade Zero — کوردی (سۆرانی)

تۆمارێکی وردی ئەوەی لەم پرۆژەیەدا کراوە، بۆ ئەوەی دواتر بەکاریبهێنیت.

## زانیارییە تەکنیکییەکان

| شت | بەها |
|---|---|
| موتور | Unreal Engine 5 (IoStore + pak) |
| کولتوور | `ar-MA` (هەڵبژێردرا بۆ RTL) |
| فۆنت | `Rabar_C.ttf` → ناوی ناوەکی `Rabar_015` (قەبارە ١٥) |
| فۆرماتی ufont | `int32 ttf_size + TTF + 4×0x00` |
| فایلی locres | `ProjectPBZ\Content\Localization\Game\ar-MA\Game.locres` |
| ئێنتڕی | ١١٢٥٦ (١٠٨٩٠ نا-بەتاڵ) |
| کلیلی AES | `4bc8a51e5381325073f2bc7d4e3089cd557c4e9b7d453901c2c795518867e01d` |
| پاک | V11، seed = `4171F376` (دەیەیی: `1097986934`) |
| پاکی کۆتایی | `zzz_Kurdish_P.pak` — 14,785,618 بایت، ٤٤ فایل |
| locres ی کۆتایی | `Game_ckb.locres` — 2,705,435 بایت |
| DLL | `version.dll` (proxy) → `version_kurdish.dll` |
| ناوی زمان | `\u200eکوردی (سۆرانی)` @ RVA `0x1B900` |
| ئینستۆلەر | `PhantomBladeZero-Kurdish-v1.0.exe` — 4,831,232 بایت |

## هەنگاوەکان

1. دەرهێنانی ئینستۆلەری عەرەبی (7-Zip) → پاکەکە + `version.dll`
2. `repak unpack` بە کلیلی AES
3. `parse_locres.py` → `locres_ar.json`
4. `translate_fast.py` (ar → ckb) → `locres_ckb.json`
5. `fix_tags.py` → `locres_ckb_fixed.json` (٩٦٩ گەڕاندنەوەی شوێنی + ٤٥ دووبارە وەرگێڕان)
6. `build_locres.py` → `Game_ckb.locres`
7. `make_fonts.py` → ٣٨ `.ufont` بە ڕەبار
8. لۆگۆی نوێ: `genlogo.cs` → `T_Logo_AR.png` (2048×909، سپی-شەفاف)
9. `repak pack --version V11 -p 1097986934`
10. `patch_dll2.py` → ناوی زمان
11. `mkpayload.py` + `csc.exe` → ئینستۆلەر

## چاکسازییەکانی دوایی (دەقی دیاریکراو)

| کلیل | نوێ |
|---|---|
| UI_StartMenu_02 / Other_All_FuncHint_010 | بەردەوامبوون لە یاری |
| UI_StartMenu_03 / UI_Setting_16 / UI_Setting_155 | دەرچوون لە یاری |
| UI_StartMenu_04 | گۆڕینی زمان |
| UI_StartMenu_09 / UI_Setting_439 | بارکردنی یاری |
| UI_SystemWidget_05 | سیستەم |
| UI_ServerCheck_05 | ... لە ڕێگەی پلاتفۆرمەوە ... |
| UI_Setting_442 | بڕۆ بۆ لیستی پاشەکەوتەکان ... |
| UI_Character_59 / Achievement_Des_65 | چەکی سێبەری جۆری بانگکردن |
| EnemyDesc_055 / Item_MedicineDes_017 / Dlg_PZ_HG2_HG_6 | «ڕێکخراو» لەبری «داعش» |
| BossNameDes_060 / Dlg_01-DDSD_LY_Hun_12 | شوێنکەوتوو لەبری فۆڵۆوەر |

## ئەوەی ماوە (نەکرا)

- کرێدیتی **«تعریب إنما»** لە مێنیوی سەرەکی: لە ئەسێتی بنەڕەتی یاری (uasset) جێگیرە.
  `retoc` نەیتوانی containerی `ProjectPBZ-Windows.utoc` بخوێنێتەوە
  (`Failed to read chunk ... ContainerHeader`).
- هەوڵی جێگرەوە: `StartMenu.js` override → مێنیو شکا (`{ButtonText}`) → پاشگەزبوونەوە.

## وانەکان

- JSی ناو `ProjectPBZ-Windows.pak` لەگەڵ وەشانی کارپێکراو ناگونجێت — مەیدە بە override.
- تاقیکردنەوە بە پەنجەرەیی ١٢٨٠×٧٢٠ (`FullscreenMode=2`).
- دوای تاقیکردنەوە `1920×1080` و `FullscreenMode=1` بگەڕێنەوە.
- `repak` seed بە دەیەیی وەردەگرێت، نەک hex.
