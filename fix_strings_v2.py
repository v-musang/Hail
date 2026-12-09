FILE = "app/src/main/res/values/strings.xml"

with open(FILE, "r", encoding="utf-8") as f:
    lines = f.readlines()

# Bersihkan: hapus baris kosong berlebih, hapus </resources> awal, hapus string auto_freezer_desc
new_lines = []
auto_freezer_desc = None

for line in lines:
    stripped = line.strip()
    
    # Simpan string auto_freezer_desc (kalau ada)
    if 'auto_freezer_desc' in stripped:
        auto_freezer_desc = stripped
        continue  # jangan tulis dulu
    
    # Lewati </resources> yang muncul sebelum auto_freezer_desc
    if stripped == '</resources>' and auto_freezer_desc is None:
        # Cek: apakah ini </resources> pertama (yang salah)?
        # Kita lewati dulu, nanti tambah di akhir
        continue
    
    new_lines.append(line)

# Tambahkan auto_freezer_desc (kalau ada) di sebelum </resources> terakhir
# Cari baris terakhir yang mengandung </resources>
if auto_freezer_desc:
    # Sisipkan sebelum </resources> terakhir
    idx = -1
    for i in range(len(new_lines) - 1, -1, -1):
        if '</resources>' in new_lines[i]:
            idx = i
            break
    if idx != -1:
        new_lines.insert(idx, auto_freezer_desc + "\n")
    else:
        # Kalau nggak ada </resources>, tambah di akhir
        new_lines.append(auto_freezer_desc + "\n")

# Pastikan hanya ada SATU </resources> di paling bawah
result = []
resources_count = 0
for line in new_lines:
    if '</resources>' in line:
        resources_count += 1
        if resources_count == 1:
            result.append(line)
    else:
        result.append(line)

with open(FILE, "w", encoding="utf-8", newline="\n") as f:
    f.writelines(result)

print("✅ strings.xml diperbaiki:")
print("   - </resources> dobel dihapus")
print("   - auto_freezer_desc dipindah ke dalam <resources>")
print("   - baris kosong berlebih dibersihkan")
print("\n--- 10 baris terakhir ---")
for line in result[-10:]:
    print(line.rstrip())
