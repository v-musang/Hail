import os

RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")

# 1. Ganti di strings.xml (English)
strings_en = f"{RES}/values/strings.xml"
if os.path.exists(strings_en):
    with open(strings_en, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Ganti teks lama jadi "Freezer (No Root)"
    content = content.replace(
        '<string name="mode_dhizuku_hide_suspend">Dhizuku (Hide + Suspend)</string>',
        '<string name="mode_dhizuku_hide_suspend">Freezer (No Root)</string>'
    )
    
    with open(strings_en, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("✅ strings.xml (EN) diubah jadi 'Freezer (No Root)'")

# 2. Ganti di values-in/strings.xml (Indonesia)
strings_in = f"{RES}/values-in/strings.xml"
if os.path.exists(strings_in):
    with open(strings_in, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Ganti teks lama jadi "Freezer (No Root)"
    content = content.replace(
        '<string name="mode_dhizuku_hide_suspend">Dhizuku (Sembunyikan + Tangguhkan)</string>',
        '<string name="mode_dhizuku_hide_suspend">Freezer (No Root)</string>'
    )
    
    with open(strings_in, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("✅ values-in/strings.xml (ID) diubah jadi 'Freezer (No Root)'")

print("\n🎉 Selesai! Push ke GitHub.")
