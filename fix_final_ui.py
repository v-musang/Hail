import os

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")

# 1. LAYOUT FREEZER: Pakai CoordinatorLayout biar FAB melayang di pojok kanan bawah
LAYOUT_FREEZER = '''<?xml version="1.0" encoding="utf-8"?>
<androidx.coordinatorlayout.widget.CoordinatorLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@drawable/bg_freezer">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="match_parent"
        android:orientation="vertical">

        <com.google.android.material.appbar.MaterialToolbar
            android:id="@+id/toolbar"
            android:layout_width="match_parent"
            android:layout_height="?attr/actionBarSize"
            android:background="@android:color/transparent"
            app:navigationIcon="@drawable/ic_back_white"
            app:title="Freezer"
            app:titleTextColor="#FFFFFF"
            app:menu="@menu/menu_freezer" />

        <TextView
            android:id="@+id/freezer_subtitle"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:paddingHorizontal="20dp"
            android:paddingBottom="12dp"
            android:text="Froze 0 app(s)"
            android:textColor="#E0FFFFFF"
            android:textSize="14sp" />

        <GridView
            android:id="@+id/freezer_grid"
            android:layout_width="match_parent"
            android:layout_height="0dp"
            android:layout_weight="1"
            android:numColumns="4"
            android:horizontalSpacing="8dp"
            android:verticalSpacing="12dp"
            android:padding="16dp"
            android:clipToPadding="false"
            android:stretchMode="columnWidth" />
    </LinearLayout>

    <com.google.android.material.floatingactionbutton.FloatingActionButton
        android:id="@+id/fab_freeze_all"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_gravity="bottom|end"
        android:layout_margin="24dp"
        android:src="@drawable/ic_round_frozen"
        app:backgroundTint="#FFFFFF"
        app:tint="#1E3A5F" />

</androidx.coordinatorlayout.widget.CoordinatorLayout>
'''
write(f"{RES}/layout/activity_freezer.xml", LAYOUT_FREEZER)

# 2. MENU TITIK TIGA (Pastikan ID-nya benar)
MENU = '''<?xml version="1.0" encoding="utf-8"?>
<menu xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto">
    <item
        android:id="@+id/action_add_app"
        android:title="Tambah Aplikasi"
        app:showAsAction="never" />
</menu>
'''
write(f"{RES}/menu/menu_freezer.xml", MENU)

# 3. WIDGET 1x1 (Kotak Kecil)
LAYOUT_WIDGET = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:gravity="center"
    android:background="#E61E3A5F"
    android:padding="4dp">

    <ImageView
        android:layout_width="40dp"
        android:layout_height="40dp"
        android:src="@drawable/ic_round_frozen"
        app:tint="#FFFFFF" />
</LinearLayout>
'''
# Perbaiki namespace app jika belum ada
LAYOUT_WIDGET = LAYOUT_WIDGET.replace(
    'xmlns:android="http://schemas.android.com/apk/res/android"',
    'xmlns:android="http://schemas.android.com/apk/res/android"\n    xmlns:app="http://schemas.android.com/apk/res-auto"'
)
write(f"{RES}/layout/widget_freezer.xml", LAYOUT_WIDGET)

INFO_WIDGET = '''<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"
    android:initialLayout="@layout/widget_freezer"
    android:minWidth="40dp"
    android:minHeight="40dp"
    android:resizeMode="horizontal|vertical"
    android:updatePeriodMillis="0"
    android:widgetCategory="home_screen" />
'''
write(f"{RES}/xml/widget_freezer_info.xml", INFO_WIDGET)

# 4. WIDGET PROVIDER (Buka FreezerActivity)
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
            val intent = Intent(context, FreezerActivity::class.java)
            val pendingIntent = PendingIntent.getActivity(
                context, 0, intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
            views.setOnClickPendingIntent(R.id.widget_root, pendingIntent)
            appWidgetManager.updateAppWidget(appWidgetId, views)
        }
    }
}
'''
write(f"{BASE}/widgets/WidgetProvider.kt", PROVIDER)

print("\n🎉 Selesai! Push ke GitHub untuk build.")
