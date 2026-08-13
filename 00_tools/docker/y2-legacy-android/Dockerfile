FROM ubuntu:22.04@sha256:0e0a0fc6d18feda9db1590da249ac93e8d5abfea8f4c3c0c849ce512b5ef8982

ARG DEBIAN_FRONTEND=noninteractive

RUN dpkg --add-architecture i386 \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
        android-sdk-libsparse-utils \
        build-essential \
        ca-certificates \
        curl \
        dos2unix \
        e2fsprogs \
        file \
        git \
        lib32stdc++6 \
        lib32z1 \
        openjdk-8-jdk \
        openjdk-17-jdk \
        python3 \
        rsync \
        unzip \
        zip \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

ENV ANDROID_ROOT=/opt/android \
    ANDROID_SDK_PATH=/opt/android/android-sdk \
    ANDROID_SDK_ROOT=/opt/android/android-sdk \
    ANDROID_NDK_PATH=/opt/android/android-ndk-r10e

COPY downloads/commandlinetools-linux-11076708_latest.zip /tmp/commandlinetools-linux.zip
COPY downloads/android-ndk-r10e-linux-x86_64.zip /tmp/android-ndk-r10e-linux-x86_64.zip

RUN mkdir -p "$ANDROID_SDK_PATH/cmdline-tools" \
    && unzip -q /tmp/commandlinetools-linux.zip -d "$ANDROID_SDK_PATH/cmdline-tools" \
    && mv "$ANDROID_SDK_PATH/cmdline-tools/cmdline-tools" \
        "$ANDROID_SDK_PATH/cmdline-tools/latest" \
    && unzip -q /tmp/android-ndk-r10e-linux-x86_64.zip -d "$ANDROID_ROOT" \
    && (yes | JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 \
        "$ANDROID_SDK_PATH/cmdline-tools/latest/bin/sdkmanager" \
        --sdk_root="$ANDROID_SDK_PATH" --licenses >/dev/null || true)

RUN JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 \
        "$ANDROID_SDK_PATH/cmdline-tools/latest/bin/sdkmanager" \
        --sdk_root="$ANDROID_SDK_PATH" \
        "platforms;android-19" "build-tools;19.1.0" \
    && rm -f /tmp/commandlinetools-linux.zip \
        /tmp/android-ndk-r10e-linux-x86_64.zip

ENV JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64 \
    PATH=/usr/lib/jvm/java-8-openjdk-amd64/bin:/opt/android/android-sdk/platform-tools:/opt/android/android-sdk/build-tools/19.1.0:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

WORKDIR /workspace/y2-rbox

CMD ["bash"]
