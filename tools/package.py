"""Make download/home-designer.zip, ready to upload to Claude. Usage: python tools/package.py"""
import os, zipfile
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); out = os.path.join(root, "download", "home-designer.zip"); n = 0; os.makedirs(os.path.dirname(out), exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for d, dirs, files in os.walk(os.path.join(root, "home-designer")):
        dirs[:] = sorted(x for x in dirs if x not in ("__pycache__", "evals"))
        for f in sorted(files):
            if not f.endswith(".pyc") and f != ".DS_Store": p = os.path.join(d, f); z.write(p, os.path.relpath(p, root)); n += 1
print(f"download/home-designer.zip: {n} files, {os.path.getsize(out) / 1024:.0f} KB")
