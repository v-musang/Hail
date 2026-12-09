package com.aistra.hail.widgets

import android.accessibilityservice.AccessibilityService
import android.view.accessibility.AccessibilityEvent
import com.aistra.hail.app.AppManager
import com.aistra.hail.app.HailData

class AutoFreezeService : AccessibilityService() {
    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        if (event?.eventType == AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) {
            val pkg = event.packageName?.toString() ?: return
            if (pkg == "com.android.systemui" || pkg == "com.aistra.hail") return
            
            // Logika: Jika aplikasi terdaftar di Hail, freeze saat keluar
            // (Versi simpel: freeze saat ini juga, nanti bisa diatur)
            if (HailData.isChecked(pkg) && !AppManager.isAppFrozen(pkg)) {
                AppManager.setAppFrozen(pkg, true)
            }
        }
    }
    override fun onInterrupt() {}
}
