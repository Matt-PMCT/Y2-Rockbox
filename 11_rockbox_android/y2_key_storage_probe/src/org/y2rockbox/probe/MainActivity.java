package org.y2rockbox.probe;

import android.app.Activity;
import android.content.ComponentName;
import android.content.Context;
import android.graphics.Typeface;
import android.media.AudioManager;
import android.os.Bundle;
import android.os.Environment;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.io.File;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

public class MainActivity extends Activity {
    private static final int MAX_LOG_LINES = 12;

    private final StringBuilder keyLog = new StringBuilder();
    private int eventCount;
    private TextView lastEventText;
    private TextView fileText;
    private TextView storageText;
    private TextView keyText;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        registerMediaButtonReceiver();

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(12, 12, 12, 12);
        root.setFocusable(true);
        root.setFocusableInTouchMode(true);

        TextView title = new TextView(this);
        title.setText("Y2 V9 Input Capture Probe");
        title.setTextSize(20);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        root.addView(title);

        TextView safety = new TextView(this);
        safety.setText("Logs input to storage. No root, no HOME intent, no /system writes, no /proc writes.");
        root.addView(safety);

        lastEventText = fixedTextView("Last input: none yet");
        fileText = fixedTextView("Log file: y2_probe_v9_input_marker.txt");
        root.addView(lastEventText);
        root.addView(fileText);

        storageText = fixedTextView("Storage status will appear here.");
        root.addView(sectionLabel("Storage"));
        root.addView(storageText);

        Button rescan = new Button(this);
        rescan.setText("Rescan storage");
        root.addView(rescan);

        Button clear = new Button(this);
        clear.setText("Clear key log");
        root.addView(clear);

        keyText = fixedTextView("Press Y2 buttons while this app is focused.");

        root.addView(sectionLabel("Key events"));
        root.addView(keyText);

        ScrollView scrollView = new ScrollView(this);
        scrollView.addView(root);
        setContentView(scrollView);

        rescan.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                updateStorageReport();
            }
        });

        clear.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                keyLog.setLength(0);
                keyText.setText("Press Y2 buttons while this app is focused.");
            }
        });

        BootLogWriter.writeMarkers(this, "MainActivity:onCreate");
        BootLogWriter.writeInput(this, "MainActivity", "onCreate");
        updateStorageReport();
        root.requestFocus();
    }

    @Override
    public boolean dispatchKeyEvent(KeyEvent event) {
        logKeyEvent("dispatchKeyEvent", event);
        if (isY2TargetKey(event.getKeyCode())) {
            return true;
        }
        return super.dispatchKeyEvent(event);
    }

    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        logKeyEvent("onKeyDown", event);
        if (isY2TargetKey(keyCode)) {
            return true;
        }
        return super.onKeyDown(keyCode, event);
    }

    @Override
    public boolean onKeyUp(int keyCode, KeyEvent event) {
        logKeyEvent("onKeyUp", event);
        if (isY2TargetKey(keyCode)) {
            return true;
        }
        return super.onKeyUp(keyCode, event);
    }

    @Override
    public boolean dispatchGenericMotionEvent(MotionEvent event) {
        logMotionEvent("dispatchGenericMotionEvent", event);
        return super.dispatchGenericMotionEvent(event);
    }

    @Override
    public boolean onGenericMotionEvent(MotionEvent event) {
        logMotionEvent("onGenericMotionEvent", event);
        return super.onGenericMotionEvent(event);
    }

    @Override
    public boolean dispatchTouchEvent(MotionEvent event) {
        logMotionEvent("dispatchTouchEvent", event);
        return super.dispatchTouchEvent(event);
    }

    @Override
    public boolean onTouchEvent(MotionEvent event) {
        logMotionEvent("onTouchEvent", event);
        return super.onTouchEvent(event);
    }

    @Override
    public boolean onTrackballEvent(MotionEvent event) {
        logMotionEvent("onTrackballEvent", event);
        return super.onTrackballEvent(event);
    }

    @Override
    protected void onDestroy() {
        unregisterMediaButtonReceiver();
        BootLogWriter.writeInput(this, "MainActivity", "onDestroy");
        super.onDestroy();
    }

    private TextView sectionLabel(String text) {
        TextView label = new TextView(this);
        label.setText(text);
        label.setTextSize(18);
        label.setTypeface(Typeface.DEFAULT_BOLD);
        label.setPadding(0, 16, 0, 4);
        return label;
    }

    private TextView fixedTextView(String text) {
        TextView view = new TextView(this);
        view.setText(text);
        view.setTextSize(14);
        view.setTypeface(Typeface.MONOSPACE);
        view.setPadding(0, 4, 0, 4);
        return view;
    }

    private void logKeyEvent(String source, KeyEvent event) {
        String now = new SimpleDateFormat("HH:mm:ss.SSS", Locale.US).format(new Date());
        String line = now + " " + source + " " + describeKeyEvent(event) + "\n";

        keyLog.insert(0, line);
        trimKeyLog();
        keyText.setText(keyLog.toString());
        eventCount++;
        lastEventText.setText("Last input #" + eventCount + ": " + source + " code=" +
                event.getKeyCode() + " " + keyName(event.getKeyCode()));
        BootLogWriter.writeInput(this, source, describeKeyEvent(event));
    }

    public static String describeKeyEvent(KeyEvent event) {
        String action = event.getAction() == KeyEvent.ACTION_DOWN ? "DOWN" :
                event.getAction() == KeyEvent.ACTION_UP ? "UP" : "OTHER";
        return "action=" + action +
                " keyCode=" + event.getKeyCode() +
                " keyName=" + keyNameStatic(event.getKeyCode()) +
                " repeat=" + event.getRepeatCount() +
                " scan=" + event.getScanCode() +
                " device=" + event.getDeviceId() +
                " source=0x" + Integer.toHexString(event.getSource());
    }

    private void logMotionEvent(String source, MotionEvent event) {
        String detail = "action=" + event.getAction() +
                " x=" + event.getX() +
                " y=" + event.getY() +
                " device=" + event.getDeviceId() +
                " source=0x" + Integer.toHexString(event.getSource());
        eventCount++;
        lastEventText.setText("Last input #" + eventCount + ": " + source + " " + detail);
        BootLogWriter.writeInput(this, source, detail);
    }

    private void trimKeyLog() {
        int lines = 0;
        for (int i = 0; i < keyLog.length(); i++) {
            if (keyLog.charAt(i) == '\n') {
                lines++;
                if (lines >= MAX_LOG_LINES) {
                    keyLog.delete(i + 1, keyLog.length());
                    return;
                }
            }
        }
    }

    private boolean isY2TargetKey(int keyCode) {
        switch (keyCode) {
            case KeyEvent.KEYCODE_DPAD_UP:
            case KeyEvent.KEYCODE_DPAD_DOWN:
            case KeyEvent.KEYCODE_DPAD_LEFT:
            case KeyEvent.KEYCODE_DPAD_RIGHT:
            case KeyEvent.KEYCODE_BACK:
            case KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE:
            case KeyEvent.KEYCODE_ENTER:
            case KeyEvent.KEYCODE_VOLUME_UP:
            case KeyEvent.KEYCODE_VOLUME_DOWN:
                return true;
            default:
                return false;
        }
    }

    private String keyName(int keyCode) {
        return keyNameStatic(keyCode);
    }

    private static String keyNameStatic(int keyCode) {
        switch (keyCode) {
            case KeyEvent.KEYCODE_DPAD_UP:
                return "DPAD_UP/wheel-up";
            case KeyEvent.KEYCODE_DPAD_DOWN:
                return "DPAD_DOWN/wheel-down";
            case KeyEvent.KEYCODE_DPAD_LEFT:
                return "DPAD_LEFT/previous";
            case KeyEvent.KEYCODE_DPAD_RIGHT:
                return "DPAD_RIGHT/next";
            case KeyEvent.KEYCODE_BACK:
                return "BACK";
            case KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE:
                return "MEDIA_PLAY_PAUSE";
            case KeyEvent.KEYCODE_ENTER:
                return "ENTER/center";
            case KeyEvent.KEYCODE_VOLUME_UP:
                return "VOLUME_UP";
            case KeyEvent.KEYCODE_VOLUME_DOWN:
                return "VOLUME_DOWN";
            default:
                return "other";
        }
    }

    private void registerMediaButtonReceiver() {
        try {
            AudioManager audioManager = (AudioManager) getSystemService(Context.AUDIO_SERVICE);
            ComponentName receiver = new ComponentName(getPackageName(), MediaButtonReceiver.class.getName());
            audioManager.registerMediaButtonEventReceiver(receiver);
            BootLogWriter.writeInput(this, "MainActivity", "registerMediaButtonEventReceiver=ok");
        } catch (RuntimeException ex) {
            BootLogWriter.writeInput(this, "MainActivity", "registerMediaButtonEventReceiver=failed");
        }
    }

    private void unregisterMediaButtonReceiver() {
        try {
            AudioManager audioManager = (AudioManager) getSystemService(Context.AUDIO_SERVICE);
            ComponentName receiver = new ComponentName(getPackageName(), MediaButtonReceiver.class.getName());
            audioManager.unregisterMediaButtonEventReceiver(receiver);
        } catch (RuntimeException ignored) {
        }
    }

    private void updateStorageReport() {
        StringBuilder report = new StringBuilder();
        report.append("Environment external: ")
                .append(Environment.getExternalStorageDirectory().getAbsolutePath())
                .append("\n\n");

        appendPathReport(report, "/storage/sdcard0");
        appendPathReport(report, "/storage/sdcard0/Music");
        appendPathReport(report, "/storage/sdcard1");
        appendPathReport(report, "/storage/sdcard1/Music");

        storageText.setText(report.toString());
    }

    private void appendPathReport(StringBuilder report, String path) {
        File file = new File(path);
        report.append(path).append("\n");
        report.append("  exists=").append(file.exists());
        report.append(" directory=").append(file.isDirectory());
        report.append(" canRead=").append(file.canRead());
        report.append(" canWriteReported=").append(file.canWrite()).append("\n");

        if (file.isDirectory() && file.canRead()) {
            String[] names = file.list();
            if (names == null) {
                report.append("  list=<null>\n");
            } else {
                report.append("  entries=").append(names.length).append("\n");
                int limit = Math.min(names.length, 5);
                for (int i = 0; i < limit; i++) {
                    report.append("    ").append(names[i]).append("\n");
                }
            }
        }
        report.append("\n");
    }
}
