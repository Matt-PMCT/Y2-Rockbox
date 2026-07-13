package org.y2rockbox.probe;

import android.app.Activity;
import android.graphics.Typeface;
import android.os.Bundle;
import android.os.Environment;
import android.view.KeyEvent;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.io.File;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

public class MainActivity extends Activity {
    private static final int MAX_LOG_LINES = 40;

    private final StringBuilder keyLog = new StringBuilder();
    private TextView storageText;
    private TextView keyText;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(12, 12, 12, 12);

        TextView title = new TextView(this);
        title.setText("Y2 V8 Launch / Key / Storage Probe");
        title.setTextSize(22);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        root.addView(title);

        TextView safety = new TextView(this);
        safety.setText("V8 auto-launch test. No root, no HOME intent, no /system writes, no /proc writes.");
        root.addView(safety);

        Button rescan = new Button(this);
        rescan.setText("Rescan storage");
        root.addView(rescan);

        Button clear = new Button(this);
        clear.setText("Clear key log");
        root.addView(clear);

        storageText = fixedTextView("Storage status will appear here.");
        keyText = fixedTextView("Press Y2 buttons while this app is focused.");

        root.addView(sectionLabel("Storage"));
        root.addView(storageText);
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
        updateStorageReport();
    }

    @Override
    public boolean dispatchKeyEvent(KeyEvent event) {
        logKeyEvent(event);
        if (isY2TargetKey(event.getKeyCode())) {
            return true;
        }
        return super.dispatchKeyEvent(event);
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

    private void logKeyEvent(KeyEvent event) {
        String action = event.getAction() == KeyEvent.ACTION_DOWN ? "DOWN" :
                event.getAction() == KeyEvent.ACTION_UP ? "UP" : "OTHER";
        String now = new SimpleDateFormat("HH:mm:ss.SSS", Locale.US).format(new Date());
        String line = now + " " + action +
                " code=" + event.getKeyCode() +
                " name=" + keyName(event.getKeyCode()) +
                " repeat=" + event.getRepeatCount() +
                " scan=" + event.getScanCode() + "\n";

        keyLog.insert(0, line);
        trimKeyLog();
        keyText.setText(keyLog.toString());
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
