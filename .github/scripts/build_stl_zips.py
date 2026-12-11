# Builds the STL zip downloads attached to this repo's latest release.
# The packs are listed in .github/stl-zips.json: each zip name maps to the folders inside
# "STL Files" that go into it, or to "*" for the whole folder. Every zip also gets the licence.
# Run by .github/workflows/stl-zips.yml. Usage: python build_stl_zips.py <output dir>
import json, os, sys, zipfile

STL = 'STL Files'
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
packs = json.load(open('.github/stl-zips.json', encoding='utf-8'))

licence = next((os.path.join(STL, f) for f in sorted(os.listdir(STL)) if f.upper().startswith('LICENSE')), None)
if licence is None:
    licence = next((f for f in ('LICENSE.txt', 'LICENSE') if os.path.exists(f)), None)

for name, folders in packs.items():
    roots = [STL] if folders == '*' else [os.path.join(STL, f) for f in folders]
    n = 0
    with zipfile.ZipFile(os.path.join(out, name), 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for root in roots:
            if not os.path.isdir(root):
                sys.exit(f'{name}: folder not found: {root}')
            for dirpath, dirnames, files in os.walk(root):
                dirnames.sort()
                for f in sorted(files):
                    p = os.path.join(dirpath, f)
                    if folders == '*' and dirpath == STL and f.upper().startswith('LICENSE'):
                        continue  # added once below as LICENSE.txt
                    z.write(p, os.path.relpath(p, STL))
                    n += 1
        if licence:
            z.write(licence, 'LICENSE.txt')
    if n == 0:
        sys.exit(f'{name}: no files')
    print(f'{name}: {n} files, {os.path.getsize(os.path.join(out, name)) / 1e6:.1f} MB')
