#!/usr/bin/env python3
import os, sys

PKG = "com.aistra.hail"
BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"
MANIFEST = "app/src/main/AndroidManifest.xml"

def ensure_dir(p): os.makedirs(p, exist_ok=True)
def write(p, c):
    ensure_dir(os.path.dirname(p))
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# ── 1. Layout widget utama ──
LAYOUT = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:padding="8dp"
    android:background="#E61E3A5F">

    <TextView
        android:id="@+id/widget_title"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:text="Freezer"
        android:textColor="#FFFFFF"
        android:textSize="15sp"
        android:textStyle="bold" />

    <TextView
        android:id="@+id/widget_subtitle"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:text="Frozen apps"
        android:textColor="#B3FFFFFF"
        android:textSize="11sp"
        android:paddingBottom="6dp" />

    <ListView
        android:id="@+id/widget_list"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:divider="@null"
        android:dividerHeight="0dp"
        android:numColumns="4"
        android:verticalSpacing="4dp"
        android:horizontalSpacing="4dp"
        android:stretchMode="columnWidth" />
</LinearLayout>
'''
write(f"{RES}/layout/widget_freezer.xml", LAYOUT)

# ── 2. Layout item ──
ITEM = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical"
    android:gravity="center"
    android:padding="4dp">

    <ImageView
        android:id="@+id/item_icon"
        android:layout_width="44dp"
        android:layout_height="44dp"
        android:scaleType="centerCrop" />

    <TextView
        android:id="@+id/item_name"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:textSize="10sp"
        android:textColor="#FFFFFF"
        android:gravity="center"
        android:maxLines="1"
        android:ellipsize="end"
        android:paddingTop="2dp" />
</LinearLayout>
'''
write(f"{RES}/layout/widget_freezer_item.xml", ITEM)

# ── 3. XML widget info ──
INFO = '''<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"
    android:initialLayout="@layout/widget_freezer"
    android:minWidth="250dp"
    android:minHeight="180dp"
    android:resizeMode="horizontal|vertical"
    android:updatePeriodMillis="0"
    android:widgetCategory="home_screen" />
'''
write(f"{RES}/xml/widget_freezer_info.xml", INFO)

# ── 4. RemoteViewsFactory ──
FACTORY = '''package com.aistra.hail.widgets

import android.content.Context
import android.content.Intent
import android.widget.RemoteViews
import android.widget.RemoteViewsService
import com.aistra.hail.R
import com.aistra.hail.app.AppInfo
import com.aistra.hail.app.AppManager
import com.aistra.hail.app.HailData
import com.aistra.hail.utils.AppIconCache
import com.aistra.hail.utils.HPackages

class WidgetFactory(private val context: Context) : RemoteViewsService.RemoteViewsFactory {

    private var items: List<AppInfo> = emptyList()

    override fun onCreate() {}

    override fun onDataSetChanged() {
        items = HailData.checkedList.filter { it.applicationInfo != null }
    }

    override fun onDestroy() { items = emptyList() }

    override fun getCount(): Int = items.size

    override fun getViewAt(position: Int): RemoteViews {
        val views = RemoteViews(context.packageName, R.layout.widget_freezer_item)
        val info = items[position]
        val pkg = info.packageName
        val appInfo = info.applicationInfo ?: return views

        views.setImageViewBitmap(
            R.id.item_icon,
            AppIconCache.getIconBitmap(context, appInfo, HPackages.myUserId)
        )
        views.setTextViewText(R.id.item_name, info.name)

        val fillIn = Intent().apply {
            putExtra(WidgetProvider.EXTRA_PACKAGE, pkg)
        }
        views.setOnClickFillInIntent(R.id.item_icon, fillIn)
        views.setOnClickFillInIntent(R.id.item_name, fillIn)
        return views
    }

    override fun getLoadingView(): RemoteViews? = null
    override fun getViewTypeCount(): Int = 1
    override fun getItemId(position: Int): Long = position.toLong()
    override fun hasStableIds(): Boolean = false
}
'''
write(f"{BASE}/widgets/WidgetFactory.kt", FACTORY)

# ── 5. RemoteViewsService ──
SERVICE = '''package com.aistra.hail.widgets

import android.content.Intent
import android.widget.RemoteViewsService

class WidgetService : RemoteViewsService() {
    override fun onGetViewFactory(intent: Intent): RemoteViewsFactory =
        WidgetFactory(applicationContext)
}
'''
write(f"{BASE}/widgets/WidgetService.kt", SERVICE)

# ── 6. WidgetProvider (baru) ──
PROVIDER = '''package com.aistra.hail.widgets

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.widget.RemoteViews
import com.aistra.hail.R
import com.aistra.hail.app.AppManager
import com.aistra.hail.app.HailData
import com.aistra.hail.utils.HPackages
import com.aistra.hail.utils.HUI
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch

class WidgetProvider : AppWidgetProvider() {

    companion object {
        const val ACTION_FREEZE_APP = "com.aistra.hail.widgets.FREEZE_APP"
        const val EXTRA_PACKAGE = "package"

        fun refreshAll(context: Context) {
            val mgr = AppWidgetManager.getInstance(context)
            val ids = mgr.getAppWidgetIds(ComponentName(context, WidgetProvider::class.java))
            ids.forEach { updateWidget(context, mgr, it) }
        }

        private fun updateWidget(context: Context, mgr: AppWidgetManager, id: Int) {
            val views = RemoteViews(context.packageName, R.layout.widget_freezer)
            val total = HailData.checkedList.count { it.applicationInfo != null }
            views.setTextViewText(R.id.widget_subtitle, "$total app(s) • tap to open")

            val svcIntent = Intent(context, WidgetService::class.java).apply {
                data = Uri.parse(toUri(Intent.URI_INTENT_SCHEME))
            }
            views.setRemoteAdapter(R.id.widget_list, svcIntent)

            val clickIntent = Intent(context, WidgetProvider::class.java).apply {
                action = ACTION_FREEZE_APP
            }
            val pending = PendingIntent.getBroadcast(
                context, 0, clickIntent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_MUTABLE
            )
            views.setPendingIntentTemplate(R.id.widget_list, pending)

            mgr.updateAppWidget(id, views)
            mgr.notifyAppWidgetViewDataChanged(id, R.id.widget_list)
        }
    }

    override fun onUpdate(ctx: Context, mgr: AppWidgetManager, ids: IntArray) {
        ids.forEach { updateWidget(ctx, mgr, it) }
    }

    override fun onReceive(context: Context, intent: Intent) {
        super.onReceive(context, intent)
        if (intent.action == ACTION_FREEZE_APP) {
            val pkg = intent.getStringExtra(EXTRA_PACKAGE) ?: return
            CoroutineScope(Dispatchers.IO).launch {
                val frozen = AppManager.isAppFrozen(pkg)
                if (!frozen) {
                    val ok = AppManager.setAppFrozen(pkg, true)
                    if (ok) HUI.showToast(R.string.msg_freeze,
                        HPackages.getApplicationInfoOrNull(pkg)?.loadLabel(context.packageManager) ?: pkg)
                }
                // launch app kalau belum frozen
                context.packageManager.getLaunchIntentForPackage(pkg)?.let {
                    it.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    context.startActivity(it)
                }
                refreshAll(context)
            }
        }
    }
}
'''
write(f"{BASE}/widgets/WidgetProvider.kt", PROVIDER)

# ── 7. Manifest: receiver + service ──
m = read(MANIFEST)

receiver_block = '''
        <receiver
            android:name=".widgets.WidgetProvider"
            android:exported="true">
            <intent-filter>
                <action android:name="android.appwidget.action.APPWIDGET_UPDATE" />
                <action android:name="com.aistra.hail.widgets.FREEZE_APP" />
            </intent-filter>
            <meta-data
                android:name="android.appwidget.provider"
                android:resource="@xml/widget_freezer_info" />
        </receiver>

        <service
            android:name=".widgets.WidgetService"
            android:exported="false"
            android:permission="android.permission.BIND_REMOTEVIEWS" />
'''

if "WidgetProvider" not in m:
    m = m.replace("</application>", receiver_block + "\n    </application>")
    with open(MANIFEST, "w", encoding="utf-8", newline="\n") as f:
        f.write(m)
    print("✅ AndroidManifest.xml: receiver + service ditambahkan")
else:
    # kalau WidgetProvider sudah ada, pastikan WidgetService juga
    if "WidgetService" not in m:
        m = m.replace("</application>",
            '\n        <service\n            android:name=".widgets.WidgetService"\n            android:exported="false"\n            android:permission="android.permission.BIND_REMOTEVIEWS" />\n    </application>')
        with open(MANIFEST, "w", encoding="utf-8", newline="\n") as f:
            f.write(m)
        print("✅ AndroidManifest.xml: service ditambahkan")
    else:
        print("⏭️  AndroidManifest.xml: sudah ada")

print("\n🎉 Selesai. Push ke GitHub untuk build:")
print("   git add -A && git commit -m 'feat: widget grid freezer v2' && git push")
