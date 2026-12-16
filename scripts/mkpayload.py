import zipfile,os,sys,hashlib,json
sys.stdout.reconfigure(encoding="utf-8",errors="replace")
T=r"C:\Users\parja\AppData\Local\Temp\opencode"
out=os.path.join(T,"payload_kurdish.zip")
files=[
 (os.path.join(T,"zzz_Kurdish_P.pak"),"ProjectPBZ/Content/Paks/~mods/zzz_Arabic_P.pak"),
 (os.path.join(T,"game_backup_mods","zzz_Arabic_P.ucas"),"ProjectPBZ/Content/Paks/~mods/zzz_Arabic_P.ucas"),
 (os.path.join(T,"game_backup_mods","zzz_Arabic_P.utoc"),"ProjectPBZ/Content/Paks/~mods/zzz_Arabic_P.utoc"),
 (os.path.join(T,"version_kurdish.dll"),"platform/steam/version.dll"),
]
man={"name":"Phantom Blade Zero - Kurdish (Sorani) Localization","version":"1.0.0","game_version":"1.0.7","font":"Rabar_015","culture":"ar-MA","files":[]}
with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for src,arc in files:
        data=open(src,"rb").read()
        z.writestr(arc,data)
        man["files"].append({"path":arc,"size":len(data),"sha256":hashlib.sha256(data).hexdigest()})
        print(arc,len(data))
    readme = """Phantom Blade Zero - کوردی (سۆرانی) v1.0

ئەم پاکێتە زمانی یاری بە کوردی (سۆرانی) دەکات و فۆنتی Rabar (قەبارە 15) بەکاردەهێنێت.

دامەزراندن:
  1. یارییەکە دابخە.
  2. ئەم بەرنامەیە بکەرەوە و شوێنی یاری هەڵبژێرە.
  3. کلیکی "دابەزاندن" بکە.

لابردن:
  فایلەکانی ناو ~mods بسڕەوە و version.dll.before-kurdish بگەڕێنەوە بۆ version.dll.
"""
    z.writestr("README.txt", readme.encode("utf-8"))
    z.writestr("manifest.json", json.dumps(man,ensure_ascii=False,indent=2).encode("utf-8"))
print("zip",out,os.path.getsize(out))
