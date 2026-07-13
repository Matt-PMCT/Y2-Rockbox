# Y2 Rockbox WSL Build Report

Date: 2026-07-13

## Result

WSL2 Ubuntu is installed and the patched Rockbox Android source now builds successfully in a Linux-local workspace.

Build workspace:

```text
~/work/y2-rockbox
```

Windows output folder:

```text
12_build_outputs/rockbox-android-y2-wsl
```

## Output Artifacts

```text
rockbox-y2-safe-debug.apk
rockbox-y2-safe.zip
manifest.xmltree.txt
```

Hashes:

```text
rockbox-y2-safe-debug.apk
SHA-256: 10F4042A93D32913B0D4844F9AC0DEDE0093F5A4FE37090937CA68493FA8F5E9

rockbox-y2-safe.zip
SHA-256: A1851C798DBB52ED2C617953F47025E298CE2B8E7927139A6986B7EFC6AB8D05

manifest.xmltree.txt
SHA-256: FD30E1A61C9457BC1227E1838132972AE39FDD7C4A4CEA2BE7CDDDED13E7F3F0
```

## Build Environment

Installed in WSL:

```text
Ubuntu 26.04 LTS
make 4.4.1
gcc 15.2.0
OpenJDK 8
OpenJDK 17
Android SDK platform android-19
Android SDK build-tools 19.1.0
Android NDK r10e Linux
i386 runtime libraries for old Android build-tools
```

Java usage:

- Java 17 is used for modern `sdkmanager`.
- Java 8 is used for the Rockbox Android build.

## Source/Build Fixes Needed

Added:

```text
00_tools/setup_wsl_rockbox_android_env.sh
00_tools/build_rockbox_y2_wsl.sh
```

Patched:

```text
11_rockbox_android/rockbox-y1/android/android.make
```

Reason:

- The old Android make rule generated `R.java` but did not pass it to the bulk `javac` command that creates `classes.jar`.
- The WSL build script stages a Linux-local source copy and normalizes script line endings before building.
- The WSL build script changes the staged copy of `tools/configure` back to Linux NDK host mode.

## Manifest Safety Check

Checked with `aapt`.

Confirmed:

```text
package: org.rockbox
launchable activity: org.rockbox.RockboxActivity
HOME category: not present
ACCESS_SUPERUSER permission: not present
Shell/root command source paths: previously removed from patched source
```

Declared permissions:

```text
android.permission.WRITE_EXTERNAL_STORAGE
android.permission.READ_PHONE_STATE
android.permission.VIBRATE
android.permission.INTERNET
```

Note:

- `aapt badging` also reports an implied `READ_EXTERNAL_STORAGE` because `WRITE_EXTERNAL_STORAGE` is requested.
- The APK is debug/self-signed and marked debuggable.

## Safety Status

The APK is built, but it is not approved for installation on the Y2 yet.

Install remains blocked because:

- stock File Manager will not open APKs
- ADB is not exposed in powered-on USB modes tested so far
- Innioasis support has not yet provided a supported sideload route

Do not install Rockbox until the harmless probe APK path or another explicitly approved install route is proven.
