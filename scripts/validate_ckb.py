import json,sys,re,collections
sys.stdout.reconfigure(encoding="utf-8",errors="replace")
T=r"C:\Users\parja\AppData\Local\Temp\opencode"
d=json.load(open(T+r"\locres_ckb.json",encoding="utf-8"))
print("entries",len(d))
nonempty=[e for e in d if e.get("value","").strip()]
print("nonempty",len(nonempty))
missing=[e for e in nonempty if not e.get("value_ckb","").strip()]
print("missing translations",len(missing))
same=[e for e in nonempty if e.get("value_ckb","")==e.get("value","")]
print("identical to source",len(same))
# placeholder check
pat=re.compile(r"<[^<>]*>|\{[^{}]*\}|%[0-9$]*[sdif]|\\n|\\t")
bad=[]
for e in nonempty:
    a=e["value"]; b=e["value_ckb"]
    ta=collections.Counter(pat.findall(a)); tb=collections.Counter(pat.findall(b))
    if ta!=tb: bad.append((e["key"],a,b,ta,tb))
print("placeholder mismatches",len(bad))
for k,a,b,ta,tb in bad[:12]:
    print("  KEY",k)
    print("   AR:",a[:120])
    print("   CK:",b[:120])
    print("   ",dict(ta),"vs",dict(tb))
# still arabic script ratio
arabic=re.compile(r"[\u0600-\u06FF]")
kurdish_specific=set("ەێۆڕڵڤژچگپھکی")
cnt=0
for e in nonempty:
    b=e["value_ckb"]
    if b and arabic.search(b):
        cnt+=1
print("translations containing arabic-script chars",cnt,"(expected: Kurdish uses Arabic script)")
# kurdish-specific chars present?
withk=sum(1 for e in nonempty if any(ch in kurdish_specific for ch in e["value_ckb"]))
print("with kurdish-specific letters",withk,"/",len(nonempty))
# empty source
print("empty source entries",len(d)-len(nonempty))
for e in d[:3]:
    print("sample",e["key"],"|",e.get("value_ckb"))
