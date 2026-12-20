import zipfile, os
root = r"D:\develop\pycharm\PyCharm 2026.2.3"
jars = []
for d in ["plugins", "lib"]:
    for dp, dn, fn in os.walk(os.path.join(root, d)):
        for f in fn:
            if f.endswith(".jar"):
                jars.append(os.path.join(dp, f))
found = {}
for j in jars:
    try:
        with zipfile.ZipFile(j) as z:
            for n in z.namelist():
                if "Pydantic" in n or "pydantic" in n:
                    found.setdefault(os.path.basename(j), []).append(n)
    except Exception:
        pass
for j, names in found.items():
    print("===", j)
    for n in names[:40]:
        print("   ", n)
