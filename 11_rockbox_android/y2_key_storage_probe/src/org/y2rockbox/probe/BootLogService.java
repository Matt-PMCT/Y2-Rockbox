package org.y2rockbox.probe;

import android.app.Service;
import android.content.Intent;
import android.os.IBinder;

public class BootLogService extends Service {
    @Override
    public int onStartCommand(final Intent intent, int flags, final int startId) {
        new Thread(new Runnable() {
            @Override
            public void run() {
                String reason = intent == null ? "service" : intent.getStringExtra("reason");
                if (reason == null) {
                    reason = "service";
                }
                BootLogWriter.writeMarkers(BootLogService.this, reason + ":start");
                sleep(15000);
                BootLogWriter.writeMarkers(BootLogService.this, reason + ":15s");
                sleep(45000);
                BootLogWriter.writeMarkers(BootLogService.this, reason + ":60s");
                launchProbeActivity();
                stopSelf(startId);
            }
        }, "Y2ProbeBootLog").start();
        return START_NOT_STICKY;
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }

    private void sleep(long millis) {
        try {
            Thread.sleep(millis);
        } catch (InterruptedException ignored) {
            Thread.currentThread().interrupt();
        }
    }

    private void launchProbeActivity() {
        BootLogWriter.writeMarkers(this, "BootLogService:launchActivity");
        Intent launch = new Intent(this, MainActivity.class);
        launch.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        launch.addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP);
        try {
            startActivity(launch);
        } catch (RuntimeException ex) {
            BootLogWriter.writeMarkers(this, "BootLogService:launchActivityFailed");
        }
    }
}
