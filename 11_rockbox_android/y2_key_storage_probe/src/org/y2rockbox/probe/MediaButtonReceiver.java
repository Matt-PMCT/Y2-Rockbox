package org.y2rockbox.probe;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.view.KeyEvent;

public class MediaButtonReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context context, Intent intent) {
        if (intent == null) {
            BootLogWriter.writeInput(context, "MediaButtonReceiver", "intent=null");
            return;
        }
        Object extra = intent.getParcelableExtra(Intent.EXTRA_KEY_EVENT);
        if (extra instanceof KeyEvent) {
            KeyEvent event = (KeyEvent) extra;
            BootLogWriter.writeInput(context, "MediaButtonReceiver", MainActivity.describeKeyEvent(event));
        } else {
            BootLogWriter.writeInput(context, "MediaButtonReceiver", "action=" + intent.getAction() + " keyEvent=null");
        }
    }
}
