#!/usr/bin/env python3
# patch_hail.py v2 — Dhizuku Hide+Suspend, sesuai struktur arrays.xml Hail asli
import os, re, shutil, sys, datetime

STAMP = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
BACKUP_DIR = f"_patch_backup_{STAMP}"

FILES = {
    "haildata":   "app/src/main/kotlin/com/aistra/hail/app/HailData.kt",
    "appmanager": "app/src/main/kotlin/com/aistra/hail/app/AppManager.kt",
    "strings":    "app/src/main/res/values/strings.xml",
    "arrays":     "app/src/main/res/values/arrays.xml",
    "strings_in": "app/src/main/res/values-in/strings.xml",
}

def fail(msg):
    print(f"❌ {msg}")
    sys.exit(1)

def check_files():
    missing = [v for v in FILES.values() if not os.path.isfile(v)]
    if missing:
        fail("File tidak ditemukan:\n  " + "\n  ".join(missing))

def backup():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    for path in FILES.values():
        if os.path.isfile(path):
            shutil.copy2(path, os.path.join(BACKUP_DIR, path.replace("/", "__")))
    print(f"📦 Backup: {BACKUP_DIR}/")

def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

def write(p, c):
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)

def must_replace(text, old, new, label):
    if new in text:
        print(f"⏭️  {label}: sudah ada, skip"); return text
    if old not in text:
        fail(f"{label}: pattern tidak ditemukan. Dibatalkan.")
    print(f"✅ {label}")
    return text.replace(old, new, 1)

def patch_haildata():
    p = FILES["haildata"]; t = read(p)
    t = must_replace(t,
        '    const val MODE_DHIZUKU_SUSPEND = DHIZUKU + SUSPEND\n',
        '    const val MODE_DHIZUKU_SUSPEND = DHIZUKU + SUSPEND\n'
        '    const val MODE_DHIZUKU_HIDE_SUSPEND = DHIZUKU + HIDE + "_" + SUSPEND\n',
        "HailData: konstanta")
    t = must_replace(t,
        '        MODE_DHIZUKU_SUSPEND,\n',
        '        MODE_DHIZUKU_SUSPEND,\n'
        '        MODE_DHIZUKU_HIDE_SUSPEND,\n',
        "HailData: WORKING_MODE_VALUES")
    write(p, t)

def patch_appmanager():
    p = FILES["appmanager"]; t = read(p)
    t = must_replace(t,
        '            endsWith(HailData.SUSPEND) -> HPackages.isAppSuspended(packageName)\n'
        '            else -> HPackages.isAppDisabled(packageName)\n',
        '            endsWith(HailData.SUSPEND) -> HPackages.isAppSuspended(packageName)\n'
        '            this == HailData.MODE_DHIZUKU_HIDE_SUSPEND ->\n'
        '                HPackages.isAppHidden(packageName) || HPackages.isAppSuspended(packageName)\n'
        '            else -> HPackages.isAppDisabled(packageName)\n',
        "AppManager: isAppFrozen")
    t = must_replace(t,
        '            HailData.MODE_DHIZUKU_SUSPEND -> HDhizuku.setAppSuspended(packageName, frozen)\n',
        '            HailData.MODE_DHIZUKU_SUSPEND -> HDhizuku.setAppSuspended(packageName, frozen)\n'
        '            HailData.MODE_DHIZUKU_HIDE_SUSPEND -> {\n'
        '                val hidden = HDhizuku.setAppHidden(packageName, frozen)\n'
        '                val suspended = HDhizuku.setAppSuspended(packageName, frozen)\n'
        '                hidden || suspended\n'
        '            }\n',
        "AppManager: setAppFrozen")
    write(p, t)

# label pakai prefix "mode_" sesuai pola Hail
LBL_EN = '    <string name="mode_dhizuku_hide_suspend">Dhizuku (Hide + Suspend)</string>\n'
LBL_IN = '    <string name="mode_dhizuku_hide_suspend">Dhizuku (Sembunyikan + Tangguhkan)</string>\n'

def patch_strings():
    p = FILES["strings"]; t = read(p)
    if "mode_dhizuku_hide_suspend" not in t:
        t = must_replace(t, "</resources>", LBL_EN + "</resources>", "strings.xml: mode_dhizuku_hide_suspend")
        write(p, t)
    else:
        print("⏭️  strings.xml: sudah ada, skip")
    p = FILES["strings_in"]
    if os.path.isfile(p):
        t = read(p)
        if "mode_dhizuku_hide_suspend" not in t:
            t = must_replace(t, "</resources>", LBL_IN + "</resources>", "values-in/strings.xml: mode_dhizuku_hide_suspend")
            write(p, t)
        else:
            print("⏭️  values-in/strings.xml: sudah ada, skip")

def patch_arrays():
    p = FILES["arrays"]; t = read(p)
    m = re.search(r'(<string-array name="working_mode_entries">)(.*?)(</string-array>)', t, re.DOTALL)
    if not m:
        fail("arrays.xml: working_mode_entries tidak ditemukan.")
    body = m.group(2)
    if "mode_dhizuku_hide_suspend" in body:
        print("⏭️  arrays.xml: entries sudah ada, skip"); return
    # sisipkan setelah baris terakhir yang mengandung 'dhizuku_suspend'
    idx = body.rfind("dhizuku_suspend")
    if idx == -1: fail("arrays.xml: tidak menemukan dhizuku_suspend.")
    end = body.find("\n", idx)
    if end == -1: end = len(body)
    insert = '\n        <item>@string/mode_dhizuku_hide_suspend</item>'
    body = body[:end] + insert + body[end:]
    t = t[:m.start(2)] + body + t[m.end(2):]
    write(p, t)
    print("✅ arrays.xml: working_mode_entries")

def main():
    print("🔧 Patch Hail v2: Dhizuku Hide + Suspend\n")
    check_files(); backup()
    patch_haildata(); patch_appmanager(); patch_strings(); patch_arrays()
    print("\n🎉 Selesai. Cek: git diff")

if __name__ == "__main__":
    main()
