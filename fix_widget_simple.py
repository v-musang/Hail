import os

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"
MANIFEST = "app/src/main/AndroidManifest.xml"

def write(p, c):
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# 1. Layout widget baru (Kotak biru, tulisan "Buka Freezer")
LAYOUT = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:gravity="center"
    android:background="#E61E3A5F"
    android:padding="12dp">

    <TextView
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:text="❄"
        android:textSize="32sp"
        android:textColor="#FFFFFF" />

    <TextView
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:text="Buka Freezer"
        android:textColor="#FFFFFF"
        android:textStyle="bold"
        android:textSize="14sp"
        android:paddingTop="4dp" />
</LinearLayout>
'''
write(f"{RES}/layout/widget_freezer.xml", LAYOUT)

# 2. Widget Info baru (Ukuran 2x1)
INFO = '''<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"
    android:initialLayout="@layout/widget_freezer"
    android:minWidth="110dp"
    android:minHeight="40dp"
    android:resizeMode="horizontal|vertical"
    android:updatePeriodMillis="0"
    android:widgetCategory="home_screen" />
'''
write(f"{RES}/xml/widget_freezer_info.xml", INFO)

# 3. WidgetProvider baru (Hanya PendingIntent)
PROVIDER = '''package com.aistra.hail.widgets

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.Context
import android.content.Intent
import android.widget.RemoteViews
import com.aistra.hail.R
import com.aistra.hail.ui.freezer.FreezerActivity

class WidgetProvider : AppWidgetProvider() {
    override fun onUpdate(context: Context, appWidgetManager: AppWidgetManager, appWidgetIds: IntArray) {
        appWidgetIds.forEach { appWidgetId ->
            val views = RemoteViews(context.packageName, R.layout.widget_freezer)
            
            // Intent untuk membuka FreezerActivity
            val intent = Intent(context, FreezerActivity::class.java)
            val pendingIntent = PendingIntent.getActivity(
                context, 0, intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
            
            // Set seluruh area widget agar bisa diklik
            views.setOnClickPendingIntent(R.id.widget_root, pendingIntent)
            appWidgetManager.updateAppWidget(appWidgetId, views)
        }
    }
}
'''
write(f"{BASE}/widgets/WidgetProvider.kt", PROVIDER)

# 4. Perbaiki Manifest (Hapus referensi ke WidgetService yang lama)
m = read(MANIFEST)
# Hapus blok service yang lama
import re
m = re.sub(r'<service\s+android:name="\.widgets\.WidgetService".*?</service>', '', m, flags=re.DOTALL)
with open(MANIFEST, "w", encoding="utf-8", newline="\n") as f:
    f.write(m)
print("✅ AndroidManifest.xml dibersihkan (WidgetService dihapus)")

print("\n🎉 Selesai! Push ke GitHub untuk build.")
