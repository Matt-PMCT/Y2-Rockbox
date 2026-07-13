package org.y2rockbox.probe;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

public class BootReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context context, Intent intent) {
        if (intent != null && Intent.ACTION_BOOT_COMPLETED.equals(intent.getAction())) {
            Intent service = new Intent(context, BootLogService.class);
            service.putExtra("reason", "BOOT_COMPLETED");
            context.startService(service);
        }
    }
}
