import os

RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")

# 1. LAYOUT UTAMA (Dibatasi 4 baris + Scroll)
LAYOUT_MAIN = '''<?xml version="1.0" encoding="utf-8"?>
<androidx.coordinatorlayout.widget.CoordinatorLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@drawable/bg_freezer">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="match_parent"
        android:orientation="vertical"
        android:paddingHorizontal="16dp"
        android:paddingTop="32dp">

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
            android:paddingBottom="16dp"
            android:text="Froze 0 app(s)"
            android:textColor="#E0FFFFFF"
            android:textSize="13sp" />

        <ScrollView
            android:layout_width="match_parent"
            android:layout_height="0dp"
            android:layout_weight="1"
            android:fillViewport="true">

            <!-- Dibatasi 380dp (kurang lebih 4 baris) -->
            <GridView
                android:id="@+id/freezer_grid"
                android:layout_width="match_parent"
                android:layout_height="380dp"
                android:layout_gravity="center"
                android:numColumns="4"
                android:horizontalSpacing="12dp"
                android:verticalSpacing="16dp"
                android:clipToPadding="false"
                android:stretchMode="columnWidth" />
        </ScrollView>
    </LinearLayout>

    <com.google.android.material.floatingactionbutton.FloatingActionButton
        android:id="@+id/fab_freeze_all"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_gravity="bottom|end"
        android:layout_marginBottom="32dp"
        android:layout_marginEnd="24dp"
        android:src="@drawable/ic_round_frozen"
        app:backgroundTint="#FFFFFF"
        app:tint="#1E3A5F" />

</androidx.coordinatorlayout.widget.CoordinatorLayout>
'''
write(f"{RES}/layout/activity_freezer.xml", LAYOUT_MAIN)

# 2. LAYOUT ITEM (Ikon Proporsional & Badge Kecil)
LAYOUT_ITEM = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical"
    android:gravity="center"
    android:padding="4dp">

    <FrameLayout
        android:layout_width="48dp"
        android:layout_height="48dp">
        
        <ImageView
            android:id="@+id/freezer_icon"
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:scaleType="centerCrop" />
            
        <TextView
            android:id="@+id/freezer_badge"
            android:layout_width="16dp"
            android:layout_height="16dp"
            android:layout_gravity="top|end"
            android:background="@drawable/bg_badge_frozen"
            android:gravity="center"
            android:text="❄"
            android:textSize="10sp"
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
        android:textSize="10sp" />
</LinearLayout>
'''
write(f"{RES}/layout/item_freezer.xml", LAYOUT_ITEM)

print("\n🎉 Selesai! Push ke GitHub.")
