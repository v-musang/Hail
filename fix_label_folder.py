import os

RES = "app/src/main/res"

def write(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(c)
    print(f"✅ {p}")

# 1. Update item_freezer.xml (tambah label folder di bawah nama)
ITEM_FREEZER = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical"
    android:gravity="center"
    android:padding="4dp">

    <FrameLayout
        android:layout_width="48dp"
        android:layout_height="48dp">
        
        <View
            android:id="@+id/color_indicator"
            android:layout_width="4dp"
            android:layout_height="match_parent"
            android:layout_gravity="start|center_vertical"
            android:background="#00000000" />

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

    <!-- LABEL FOLDER -->
    <TextView
        android:id="@+id/freezer_label"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:textSize="8sp"
        android:textColor="#CCFFFFFF"
        android:maxLines="1" />
</LinearLayout>
'''
write(f"{RES}/layout/item_freezer.xml", ITEM_FREEZER)

# 2. Update item_add_app.xml (tambah label folder di kanan nama)
ITEM_ADD = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="horizontal"
    android:padding="12dp"
    android:gravity="center_vertical">
    
    <View
        android:id="@+id/color_indicator"
        android:layout_width="6dp"
        android:layout_height="36dp"
        android:layout_marginEnd="12dp"
        android:background="#00000000" />

    <ImageView
        android:id="@+id/app_icon"
        android:layout_width="40dp"
        android:layout_height="40dp" />
        
    <LinearLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:orientation="vertical"
        android:paddingStart="12dp">

        <TextView
            android:id="@+id/app_name"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:textColor="#FFFFFF" />

        <!-- LABEL FOLDER -->
        <TextView
            android:id="@+id/app_label"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:textSize="10sp"
            android:textColor="#CCFFFFFF" />
    </LinearLayout>
        
    <CheckBox
        android:id="@+id/app_checkbox"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content" />
</LinearLayout>
'''
write(f"{RES}/layout/item_add_app.xml", ITEM_ADD)

print("\n🎉 Selesai! Layout item diperbarui (label folder ditambahkan).")
print("Sekarang tinggal update Kotlin untuk mengisi labelnya.")
