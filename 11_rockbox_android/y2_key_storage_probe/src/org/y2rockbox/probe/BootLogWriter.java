package org.y2rockbox.probe;

import android.content.Context;
import android.os.Build;
import android.os.Environment;

import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

public final class BootLogWriter {
    private static final String FILE_NAME = "y2_probe_v9_input_marker.txt";

    private BootLogWriter() {
    }

    public static void writeMarkers(Context context, String reason) {
        String now = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss.SSS Z", Locale.US).format(new Date());
        String line = now +
                " reason=" + reason +
                " package=" + context.getPackageName() +
                " sdk=" + Build.VERSION.SDK_INT +
                " externalState=" + Environment.getExternalStorageState() +
                "\n";

        writeToDir(Environment.getExternalStorageDirectory(), line);
        writeToDir(new File("/sdcard"), line);
        writeToDir(new File("/mnt/sdcard"), line);
        writeToDir(new File("/storage/sdcard0"), line);
        File externalFiles = context.getExternalFilesDir(null);
        if (externalFiles != null) {
            writeToDir(externalFiles, line);
        }
    }

    public static void writeInput(Context context, String source, String detail) {
        String now = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss.SSS Z", Locale.US).format(new Date());
        String line = now +
                " inputSource=" + source +
                " detail=" + detail +
                " package=" + context.getPackageName() +
                " sdk=" + Build.VERSION.SDK_INT +
                " externalState=" + Environment.getExternalStorageState() +
                "\n";
        writeToDir(Environment.getExternalStorageDirectory(), line);
        writeToDir(new File("/sdcard"), line);
        writeToDir(new File("/mnt/sdcard"), line);
        writeToDir(new File("/storage/sdcard0"), line);
        File externalFiles = context.getExternalFilesDir(null);
        if (externalFiles != null) {
            writeToDir(externalFiles, line);
        }
    }

    private static void writeToDir(File dir, String line) {
        if (dir == null) {
            return;
        }
        try {
            if (!dir.exists() || !dir.isDirectory()) {
                return;
            }
            File out = new File(dir, FILE_NAME);
            FileWriter writer = new FileWriter(out, true);
            try {
                writer.write(line);
            } finally {
                writer.close();
            }
        } catch (IOException ignored) {
        } catch (SecurityException ignored) {
        }
    }
}
