import zipfile, os, io
root = r"D:\develop\pycharm\PyCharm 2026.2.3\plugins"
dirs = ["python", "python-ce", "python-django"]
jars = []
for d in dirs:
    p = os.path.join(root, d)
    for dp, dn, fn in os.walk(p):
        for f in fn:
            if f.endswith(".jar"):
                jars.append(os.path.join(dp, f))
print("jars", len(jars))
for j in jars:
    try:
        with zipfile.ZipFile(j) as z:
            for n in z.namelist():
                if n.endswith((".properties", ".xml", ".html")) and "nspection" in n:
                    try:
                        data = z.read(n).decode("utf-8", "ignore")
                    except Exception:
                        continue
                    if "ydantic" in data:
                        print("===", os.path.basename(j), "::", n)
    except Exception:
        pass
