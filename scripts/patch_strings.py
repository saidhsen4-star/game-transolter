import json, sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
T = r"C:\Users\parja\AppData\Local\Temp\opencode"
P = os.path.join(T, "locres_ckb_fixed.json")
data = json.load(open(P, encoding="utf-8"))
idx = {e["key"]: e for e in data}

FULL = {
    "UI_StartMenu_02": "بەردەوامبوون لە یاری",
    "Other_All_FuncHint_010": "بەردەوامبوون لە یاری",
    "UI_StartMenu_03": "دەرچوون لە یاری",
    "UI_Setting_16": "دەرچوون لە یاری",
    "UI_Setting_155": "دەرچوون لە یاری",
    "UI_StartMenu_04": "گۆڕینی زمان",
    "UI_StartMenu_09": "بارکردنی یاری",
    "UI_Setting_439": "بارکردنی یاری",
    "UI_SystemWidget_05": "سیستەم",
    "UI_ServerCheck_05": "تێکچوونی فایلەکانی یارییەکە دۆزرایەوە، تکایە دامەزراندنەکە لە ڕێگەی پلاتفۆرمەوە چاک بکەرەوە یان دووبارە یارییەکە دابەزێنە",
    "UI_Setting_442": "بڕۆ بۆ لیستی پاشەکەوتەکان بۆ بینین و بارکردنی پێشکەوتنی پێشتر پاشەکەوتکراو.",
    "UI_Help_Empty": "دەتوانیت لێرەدا پێداچوونەوە بەو ڕێنماییانەدا بکەیت کە پێشتر دەرکەوتوون.",
    "UI_Character_59": "دوو چەکی سێبەری جۆری بانگکردن ناتوانرێت پێکەوە تەیار بکرێن.",
    "Achievement_Des_65": "یەکەیەکی پشتگیری بانگ بکە بە بەکارهێنانی هەر چەکێکی سێبەری جۆری بانگکردن",
}

REPL = [
    ("EnemyDesc_055", "چەکدارانی داعش", "چەکدارانی ڕێکخراوەکە"),
    ("Item_MedicineDes_017", "ماڵی مارەکانی داعش", "ماڵی مارەکانی ڕێکخراوەکە"),
    ("Dlg_PZ_HG2_HG_6", '"داعش"ەوە', "«ڕێکخراوەکە»ەوە"),
    ("BossNameDes_060", "چوار فۆڵۆوەر<Blue>ناوەکی</>سەر", "چوار شوێنکەوتووی <Blue>ناوەکی</> سەر"),
    ("BossNameDes_060", "فەرمانی...<Blue>ناوەکی</>شوێنی", "فەرمانی <Blue>ناوەکی</>، شوێنی"),
    ("BossNameDes_060", "دەبرد<Blue>خاتوون", "دەبرد <Blue>خاتوون"),
    ("BossNameDes_060", "دێت<Blue>خاتوون", "دێت <Blue>خاتوون"),
    ("BossNameDes_060", "ئەو تامەزرۆییەتی.<Blue>گو هێ</>بە", "ئەو تامەزرۆییەتی <Blue>گو هێ</> بە"),
    ("Dlg_01-DDSD_LY_Hun_12", "فۆڵۆوەری", "شوێنکەوتووی"),
    ("Weapon_Function_002_5", "/> بکە بۆ", "/> داگرە بۆ"),
    ("Weapon_FunctionDes_010_Skill", "/>بەکارهێنان<", "/> بەکاربهێنە <"),
    ("Weapon_FunctionDes_010_Skill", "/>بۆ ئەنجامدانی", "/> بۆ ئەنجامدانی"),
    ("Dlg_FJZL_Investigate_XiaoZhangBiaoZhi_1", "وا بوو<Blue>", "وا بوو <Blue>"),
    ("Dlg_FJZL_Investigate_XiaoZhangBiaoZhi_1", "</>بە وڵاتدا", "</> بە وڵاتدا"),
]

changed = 0
for k, v in FULL.items():
    if k in idx:
        idx[k]["value_ckb"] = v
        changed += 1
    else:
        print("MISSING KEY", k)

for k, old, new in REPL:
    e = idx.get(k)
    if not e:
        print("MISSING", k); continue
    v = e.get("value_ckb", "")
    if old not in v:
        print("NOT FOUND in", k, ":", old); continue
    e["value_ckb"] = v.replace(old, new)
    changed += 1

json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("changed:", changed, "entries:", len(data))
