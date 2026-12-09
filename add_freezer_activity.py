#!/usr/bin/env python3
import os

PKG = "com.aistra.hail"
BASE = f"app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"
MANIFEST = "app/src/main/AndroidManifest.xml"

def ensure_dir(p): os.makedirs(p, exist_ok=True)
def write(p, c):
    ensure_dir(os.path.dirname(p))
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# ── 1. Activity Kotlin ──
ACTIVITY = '''package com.aistra.hail.ui.freezer

import android.os.Bundle
import android.view.View
import android.view.ViewGroup
import android.widget.BaseAdapter
import android.widget.GridView
import android.widget.ImageView
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import com.aistra.hail.R
import com.aistra.hail.app.AppInfo
import com.aistra.hail.app.AppManager
import com.aistra.hail.app.HailData
import com.aistra.hail.utils.HUI
import com.google.android.material.appbar.MaterialToolbar
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch

class FreezerActivity : AppCompatActivity() {

    private lateinit var grid: GridView
    private lateinit var subtitle: TextView
    private val adapter = FreezerAdapter()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_freezer)
        setSupportActionBar(findViewById<MaterialToolbar>(R.id.toolbar))
        supportActionBar?.title = "Freezer"
        supportActionBar?.setDisplayHomeAsUpEnabled(true)

        subtitle = findViewById(R.id.freezer_subtitle)
        grid = findViewById(R.id.freezer_grid)
        grid.adapter = adapter

        grid.setOnItemClickListener { _, _, pos, _ ->
            val info = adapter.items[pos]
            CoroutineScope(Dispatchers.IO).launch {
                val frozen = AppManager.isAppFrozen(info.packageName)
                AppManager.setAppFrozen(info.packageName, !frozen)
                runOnUiThread {
                    HUI.showToast(
                        if (!frozen) R.string.msg_freeze else R.string.msg_unfreeze,
                        info.name
                    )
                    reload()
                }
            }
        }

        reload()
    }

    override fun onSupportNavigateUp(): Boolean {
        onBackPressedDispatcher.onBackPressed(); return true
    }

    private fun reload() {
        adapter.items = HailData.checkedList.filter { it.applicationInfo != null }
        adapter.notifyDataSetChanged()
        val total = adapter.items.size
        val frozen = adapter.items.count { AppManager.isAppFrozen(it.packageName) }
        subtitle.text = "$frozen / $total app(s) frozen"
    }

    private inner class FreezerAdapter : BaseAdapter() {
        var items: List<AppInfo> = emptyList()

        override fun getCount(): Int = items.size
        override fun getItem(position: Int): Any = items[position]
        override fun getItemId(position: Int): Long = position.toLong()

        override fun getView(position: Int, convertView: View?, parent: ViewGroup?): View {
            val v = convertView ?: layoutInflater.inflate(R.layout.item_freezer, parent, false)
            val info = items[position]
            val icon = v.findViewById<ImageView>(R.id.freezer_icon)
            val name = v.findViewById<TextView>(R.id.freezer_name)
            val badge = v.findViewById<TextView>(R.id.freezer_badge)

            info.applicationInfo?.let {
                icon.setImageDrawable(it.loadIcon(packageManager))
            } ?: icon.setImageDrawable(packageManager.defaultActivityIcon)
            name.text = info.name

            val frozen = AppManager.isAppFrozen(info.packageName)
            badge.visibility = if (frozen) View.VISIBLE else View.GONE
            v.alpha = if (frozen) 0.6f else 1f
            return v
        }
    }
}
'''
write(f"{BASE}/ui/freezer/FreezerActivity.kt", ACTIVITY)

# ── 2. Layout Activity ──
LAYOUT = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:background="#1E3A5F">

    <com.google.android.material.appbar.MaterialToolbar
        android:id="@+id/toolbar"
        android:layout_width="match_parent"
        android:layout_height="?attr/actionBarSize"
        android:background="#1E3A5F"
        app:titleTextColor="#FFFFFF"
        xmlns:app="http://schemas.android.com/apk/res-auto" />

    <TextView
        android:id="@+id/freezer_subtitle"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:padding="16dp"
        android:text="0 app(s) frozen"
        android:textColor="#CCFFFFFF"
        android:textSize="14sp" />

    <GridView
        android:id="@+id/freezer_grid"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:numColumns="4"
        android:horizontalSpacing="8dp"
        android:verticalSpacing="8dp"
        android:padding="8dp"
        android:stretchMode="columnWidth" />
</LinearLayout>
'''
write(f"{RES}/layout/activity_freezer.xml", LAYOUT)

# ── 3. Layout item ──
ITEM = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical"
    android:gravity="center"
    android:padding="4dp">

    <FrameLayout
        android:layout_width="56dp"
        android:layout_height="56dp">
        <ImageView
            android:id="@+id/freezer_icon"
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:scaleType="centerCrop" />
        <TextView
            android:id="@+id/freezer_badge"
            android:layout_width="20dp"
            android:layout_height="20dp"
            android:layout_gravity="top|end"
            android:background="#FFFFFF"
            android:gravity="center"
            android:text="❄"
            android:textColor="#1E3A5F"
            android:visibility="gone" />
    </FrameLayout>

    <TextView
        android:id="@+id/freezer_name"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:gravity="center"
        android:maxLines="1"
        android:ellipsize="end"
        android:paddingTop="4dp"
        android:textColor="#FFFFFF"
        android:textSize="10sp" />
</LinearLayout>
'''
write(f"{RES}/layout/item_freezer.xml", ITEM)

# ── 4. Manifest: tambah activity ──
m = read(MANIFEST)
block = '''
        <activity
            android:name=".ui.freezer.FreezerActivity"
            android:exported="true"
            android:label="Freezer" />
'''
if "FreezerActivity" not in m:
    m = m.replace("</application>", block + "\n    </application>")
    with open(MANIFEST, "w", encoding="utf-8", newline="\n") as f:
        f.write(m)
    print("✅ AndroidManifest.xml: FreezerActivity ditambahkan")
else:
    print("⏭️  AndroidManifest.xml: FreezerActivity sudah ada")

print("\n🎉 Selesai. Push untuk build.")
