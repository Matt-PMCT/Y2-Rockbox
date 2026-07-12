param(
    [string]$Configuration = "debug"
)

$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$sdkRoot = Join-Path $repoRoot "00_tools\android-sdk"
$cmdlineZip = Join-Path $repoRoot "00_tools\commandlinetools-win-14742923_latest.zip"
$cmdlineLatest = Join-Path $sdkRoot "cmdline-tools\latest"
$sdkManager = Join-Path $cmdlineLatest "bin\sdkmanager.bat"
$buildToolsVersion = "35.0.0"
$platformVersion = "android-19"
$buildTools = Join-Path $sdkRoot "build-tools\$buildToolsVersion"
$androidJar = Join-Path $sdkRoot "platforms\$platformVersion\android.jar"
$outRoot = Join-Path $repoRoot "12_build_outputs\y2-key-storage-probe"
$objDir = Join-Path $outRoot "obj"
$dexDir = Join-Path $outRoot "dex"
$unsignedApk = Join-Path $outRoot "y2-key-storage-probe-unsigned.apk"
$alignedApk = Join-Path $outRoot "y2-key-storage-probe-aligned.apk"
$signedApk = Join-Path $outRoot "y2-key-storage-probe-debug.apk"
$keystore = Join-Path $outRoot "debug.keystore"

function Ensure-Directory([string]$path) {
    if (-not (Test-Path $path)) {
        New-Item -ItemType Directory -Path $path | Out-Null
    }
}

function Assert-NativeSuccess([string]$step) {
    if ($LASTEXITCODE -ne 0) {
        throw "$step failed with exit code $LASTEXITCODE."
    }
}

function Ensure-CommandLineTools {
    if (Test-Path $sdkManager) {
        Write-Host "Android command-line tools already present."
        return
    }

    Ensure-Directory (Join-Path $repoRoot "00_tools")
    Ensure-Directory $sdkRoot

    if ((Test-Path $cmdlineZip) -and ((Get-Item $cmdlineZip).Length -eq 0)) {
        Write-Host "Removing zero-byte command-line tools download."
        Remove-Item -Force $cmdlineZip
    }

    if (-not (Test-Path $cmdlineZip)) {
        $url = "https://dl.google.com/android/repository/commandlinetools-win-14742923_latest.zip"
        Write-Host "Downloading Android command-line tools from $url"
        & curl.exe -L --fail --retry 3 --output $cmdlineZip $url
        Assert-NativeSuccess "Downloading Android command-line tools"
        if ((-not (Test-Path $cmdlineZip)) -or ((Get-Item $cmdlineZip).Length -eq 0)) {
            throw "Android command-line tools download failed or produced an empty file."
        }
    }

    $tmp = Join-Path $outRoot "cmdline-tools-extract"
    if (Test-Path $tmp) {
        Remove-Item -Recurse -Force $tmp
    }
    Ensure-Directory $tmp
    Write-Host "Extracting Android command-line tools."
    Expand-Archive -Path $cmdlineZip -DestinationPath $tmp -Force
    Ensure-Directory (Split-Path $cmdlineLatest -Parent)
    if (Test-Path $cmdlineLatest) {
        Remove-Item -Recurse -Force $cmdlineLatest
    }
    Move-Item -Path (Join-Path $tmp "cmdline-tools") -Destination $cmdlineLatest
}

function Ensure-AndroidPackages {
    if ((Test-Path $androidJar) -and (Test-Path (Join-Path $buildTools "aapt2.exe"))) {
        Write-Host "Android platform and build-tools already present."
        return
    }

    $env:ANDROID_SDK_ROOT = $sdkRoot
    $packages = @(
        "platforms;$platformVersion",
        "build-tools;$buildToolsVersion"
    )

    $yes = "y`n" * 20
    Write-Host "Accepting Android SDK licenses for local build tooling."
    $yes | & $sdkManager --sdk_root=$sdkRoot --licenses | Out-Host
    Assert-NativeSuccess "Accepting Android SDK licenses"
    Write-Host "Installing Android SDK packages: $($packages -join ', ')"
    & $sdkManager --sdk_root=$sdkRoot @packages
    Assert-NativeSuccess "Installing Android SDK packages"
}

function Build-Apk {
    if (Test-Path $outRoot) {
        Remove-Item -Recurse -Force $outRoot
    }
    Ensure-Directory $outRoot
    Ensure-Directory $objDir
    Ensure-Directory $dexDir

    $aapt2 = Join-Path $buildTools "aapt2.exe"
    $d8 = Join-Path $buildTools "d8.bat"
    $zipalign = Join-Path $buildTools "zipalign.exe"
    $apksigner = Join-Path $buildTools "apksigner.bat"

    Write-Host "Linking manifest."
    & $aapt2 link `
        -I $androidJar `
        --manifest (Join-Path $PSScriptRoot "AndroidManifest.xml") `
        -o $unsignedApk
    Assert-NativeSuccess "Linking manifest"

    Write-Host "Compiling Java."
    $sources = Get-ChildItem -Path (Join-Path $PSScriptRoot "src") -Filter "*.java" -Recurse |
        Select-Object -ExpandProperty FullName
    & javac -source 1.7 -target 1.7 -bootclasspath $androidJar -d $objDir $sources
    Assert-NativeSuccess "Compiling Java"

    Write-Host "Dexing classes."
    $classFiles = Get-ChildItem -Path $objDir -Filter "*.class" -Recurse |
        Select-Object -ExpandProperty FullName
    if (-not $classFiles) {
        throw "No Java class files were produced."
    }
    & $d8 --min-api 19 --lib $androidJar --output $dexDir $classFiles
    Assert-NativeSuccess "Dexing classes"
    if (-not (Test-Path (Join-Path $dexDir "classes.dex"))) {
        throw "D8 did not produce classes.dex."
    }

    Write-Host "Adding classes.dex to APK."
    Push-Location $dexDir
    try {
        & jar uf $unsignedApk "classes.dex"
        Assert-NativeSuccess "Adding classes.dex to APK"
    } finally {
        Pop-Location
    }

    Write-Host "Zipaligning APK."
    & $zipalign -f 4 $unsignedApk $alignedApk
    Assert-NativeSuccess "Zipaligning APK"

    if (-not (Test-Path $keystore)) {
        Write-Host "Creating debug keystore."
        & keytool -genkeypair `
            -keystore $keystore `
            -storepass android `
            -keypass android `
            -alias androiddebugkey `
            -keyalg RSA `
            -keysize 2048 `
            -validity 10000 `
            -dname "CN=Android Debug,O=Android,C=US"
        Assert-NativeSuccess "Creating debug keystore"
    }

    Write-Host "Signing APK."
    & $apksigner sign `
        --ks $keystore `
        --ks-pass pass:android `
        --key-pass pass:android `
        --out $signedApk `
        $alignedApk
    Assert-NativeSuccess "Signing APK"

    Write-Host "Verifying APK signature."
    & $apksigner verify --verbose $signedApk
    Assert-NativeSuccess "Verifying APK signature"
    Write-Host "Built $signedApk"
}

Ensure-CommandLineTools
Ensure-AndroidPackages
Build-Apk
