import os

BASE = "app/src/main/kotlin/com/aistra/hail"
RES = "app/src/main/res"
MANIFEST = "app/src/main/AndroidManifest.xml"

def write(p, c):
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")
def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

# 1. Layout Utama Freezer (Gradasi Biru & Rapi)
LAYOUT = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:background="@drawable/bg_freezer">

    <com.google.android.material.appbar.MaterialToolbar
        android:id="@+id/toolbar"
        android:layout_width="match_parent"
        android:layout_height="?attr/actionBarSize"
        android:background="@android:color/transparent"
        app:title="Freezer"
        app:titleTextColor="#FFFFFF"
        app:navigationIcon="@drawable/ic_back_white" />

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
        android:verticalSpacing="16dp"
        android:padding="16dp"
        android:clipToPadding="false"
        android:stretchMode="columnWidth" />
</LinearLayout>
'''
write(f"{RES}/layout/activity_freezer.xml", LAYOUT)

# 2. Layout Item (Ikon Besar + Badge + Teks)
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
            android:scaleType="centerCrop"
            android:background="@drawable/bg_icon_rounded"
            android:clipToOutline="true" />
            
        <TextView
            android:id="@+id/freezer_badge"
            android:layout_width="22dp"
            android:layout_height="22dp"
            android:layout_gravity="top|end"
            android:layout_margin="4dp"
            android:background="@drawable/bg_badge_frozen"
            android:gravity="center"
            android:text="❄"
            android:textSize="12sp"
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
        android:paddingTop="8dp"
        android:textColor="#FFFFFF"
        android:textSize="11sp" />
</LinearLayout>
'''
write(f"{RES}/layout/item_freezer.xml", ITEM)

# 3. Drawable: Background Gradasi
BG_FREEZER = '''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <gradient
        android:startColor="#1A2980"
        android:endColor="#26D0CE"
        android:angle="270" />
</shape>
'''
write(f"{RES}/drawable/bg_freezer.xml", BG_FREEZER)

# 4. Drawable: Background Ikon Rounded
BG_ICON = '''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <corners android:radius="12dp" />
    <solid android:color="#33000000" />
</shape>
'''
write(f"{RES}/drawable/bg_icon_rounded.xml", BG_ICON)

# 5. Drawable: Badge Bulat
BG_BADGE = '''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval">
    <solid android:color="#FFFFFF" />
</shape>
'''
write(f"{RES}/drawable/bg_badge_frozen.xml", BG_BADGE)

# 6. Drawable: Ikon Back
IC_BACK = '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp"
    android:viewportWidth="24" android:viewportHeight="24"
    android:tint="#FFFFFF">
    <path android:fillColor="@android:color/white"
        android:pathData="M20,11H7.83l5.59,-5.59L12,4l-8,8 8,8 1.41,-1.41L7.83,13H20v-2z"/>
</vector>
'''
write(f"{RES}/drawable/ic_back_white.xml", IC_BACK)

# 7. Activity Kotlin (Rapi & Berfungsi)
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
        
        val toolbar = findViewById<MaterialToolbar>(R.id.toolbar)
        setSupportActionBar(toolbar)
        supportActionBar?.setDisplayShowTitleEnabled(false)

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

    private fun reload() {
        adapter.items = HailData.checkedList.filter { it.applicationInfo != null }
        adapter.notifyDataSetChanged()
        val total = adapter.items.size
        val frozen = adapter.items.count { AppManager.isAppFrozen(it.packageName) }
        subtitle.text = "Froze $frozen app(s) dari $total terpilih"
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
            v.alpha = if (frozen) 0.6f else 1f // Redupkan jika dibekukan
            return v
        }
    }
}
'''
write(f"{BASE}/ui/freezer/FreezerActivity.kt", ACTIVITY)

print("\n🎉 Selesai! Semua file di-poles. Push ke GitHub untuk build.")
