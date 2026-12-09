FILE = "app/src/main/res/values/strings.xml"

with open(FILE, "r", encoding="utf-8") as f:
    content = f.read()

start_tag = "<resources>"
end_tag = "</resources>"

start_idx = content.find(start_tag)
end_idx = content.rfind(end_tag)

if start_idx == -1:
    print("❌ Tag <resources> tidak ditemukan! File mungkin rusak total.")
    exit(1)

# Ambil isi di dalam <resources>
inner_content = content[start_idx + len(start_tag):end_idx if end_idx != -1 else len(content)]

# Hapus semua tag <resources> atau </resources> yang nyasar di dalam isi
inner_content = inner_content.replace("<resources>", "")
inner_content = inner_content.replace("</resources>", "")

# Bersihkan baris kosong berlebih
lines = [line for line in inner_content.splitlines() if line.strip()]
clean_inner = "\n".join(lines)

# Rakit ulang dengan format yang benar
result = f'<?xml version="1.0" encoding="utf-8"?>\n<resources>\n{clean_inner}\n</resources>\n'

with open(FILE, "w", encoding="utf-8", newline="\n") as f:
    f.write(result)

print("✅ strings.xml telah dibersihkan total!")
print("\n--- 10 baris terakhir ---")
for line in result.strip().splitlines()[-10:]:
    print(line)
