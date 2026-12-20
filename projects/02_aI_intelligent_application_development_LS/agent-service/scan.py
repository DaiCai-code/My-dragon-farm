import zipfile, glob, io, re, os
root = r"D:\develop\pycharm\PyCharm 2026.2.3"
jars = []
for d in ["plugins", "lib"]:
    for dirpath, dirnames, filenames in os.walk(os.path.join(root, d)):
        for f in filenames:
            if f.endswith(".jar"):
                jars.append(os.path.join(dirpath, f))
print("jars:", len(jars))
hits = []
for j in jars:
    try:
        with zipfile.ZipFile(j) as z:
            names = [n for n in z.namelist() if "pydantic" in n.lower()]
            if names:
                hits.append((j, names[:10]))
    except Exception:
        pass
for j, n in hits:
    print(j)
    for x in n:
        print("   ", x)
