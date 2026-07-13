# Y2 Android Hidden Entrypoint Map

Generated offline from decompiled manifests. This report does not prove that an entrypoint is reachable from the stock Y2 UI; it only shows what the APKs declare.

## Summary

- Settings: package `com.android.settings`, components 171, exported/filter-addressable 151, interesting 151
- FileManager: package `com.mediatek.filemanager`, components 5, exported/filter-addressable 5, interesting 5
- PackageInstaller: package `com.android.packageinstaller`, components 5, exported/filter-addressable 3, interesting 5
- MyLauncher: package `com.innioasis.y2`, components 75, exported/filter-addressable 10, interesting 34

## Interesting Entrypoints

### Settings (`com.android.settings`)

- `com.android.settings.Settings`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.LAUNCHER, android.intent.category.APP_SETTINGS`

- `com.android.settings.SubSettings`
  - type: `activity`
  - exported: `not-explicit`

- `com.android.settings.Settings$WirelessSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.WIRELESS_SETTINGS, android.settings.AIRPLANE_MODE_SETTINGS, android.settings.NFC_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.Settings$WifiSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.WIFI_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH, com.android.settings.SHORTCUT`

- `com.android.settings.wifi.WifiPickerActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.net.wifi.PICK_WIFI_NETWORK`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.wifi.WifiSetupActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, com.android.net.wifi.SETUP_WIFI_NETWORK`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.wifi.WifiSettingsForSetupWizardXL`
  - type: `activity`
  - exported: `True`

- `com.android.settings.Settings$AdvancedWifiSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.WIFI_IP_SETTINGS`
  - filter 1 categories: `android.intent.category.VOICE_LAUNCH, android.intent.category.DEFAULT`

- `com.android.settings.wifi.WifiInfo`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEVELOPMENT_PREFERENCE, android.intent.category.DEFAULT`

- `com.android.settings.wifi.WifiConfigInfo`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEVELOPMENT_PREFERENCE, android.intent.category.DEFAULT`

- `com.android.settings.wifi.WifiAPITest`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEVELOPMENT_PREFERENCE, android.intent.category.DEFAULT`

- `com.android.settings.wifi.WifiStatusTest`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEVELOPMENT_PREFERENCE, android.intent.category.DEFAULT`

- `com.android.settings.Settings$WifiGprsSelectorActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.net.wifi.PICK_WIFI_NETWORK_AND_GPRS`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.ApnSettings`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.APN_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.Settings$BluetoothSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.BLUETOOTH_SETTINGS`
  - filter 1 categories: `android.intent.category.VOICE_LAUNCH, com.android.settings.SHORTCUT, android.intent.category.DEFAULT`

- `com.android.settings.bluetooth.DevicePickerActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.bluetooth.devicepicker.action.LAUNCH`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$TetherSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH, com.android.settings.SHORTCUT`

- `com.android.settings.Settings$TetherWifiSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH, com.android.settings.SHORTCUT`

- `com.android.settings.Settings$WifiP2pSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.Settings$VpnSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.net.vpn.SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH, com.android.settings.SHORTCUT`

- `com.android.settings.Settings$DateTimeSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.DATE_SETTINGS, android.intent.action.QUICK_CLOCK`
  - filter 1 categories: `android.intent.category.VOICE_LAUNCH, android.intent.category.DEFAULT`

- `com.android.settings.DateTimeSettingsSetupWizard`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `(none)`

- `com.android.settings.Settings$LocalePickerActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.LOCALE_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.Settings$InputMethodAndLanguageSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.INPUT_METHOD_SETTINGS`
  - filter 1 categories: `android.intent.category.VOICE_LAUNCH, android.intent.category.DEFAULT`

- `com.android.settings.Settings$KeyboardLayoutPickerActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$SpellCheckersSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.VOICE_LAUNCH, android.intent.category.DEFAULT`

- `com.android.settings.inputmethod.InputMethodAndSubtypeEnablerActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.INPUT_METHOD_SUBTYPE_SETTINGS`
  - filter 1 categories: `android.intent.category.VOICE_LAUNCH, android.intent.category.DEFAULT`

- `com.android.settings.Settings$UserDictionarySettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.USER_DICTIONARY_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.inputmethod.UserDictionaryAddWordActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `com.android.settings.USER_DICTIONARY_INSERT, com.android.settings.USER_DICTIONARY_EDIT`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.Settings$AudioProfileSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, com.android.settings.SOUND_SETTINGS, android.settings.SOUND_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH, com.android.settings.SHORTCUT`

- `com.android.settings.Settings$SoundSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, com.android.settings.SOUND_SETTINGS, android.settings.SOUND_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH, com.android.settings.SHORTCUT`

- `com.android.settings.Settings$DisplaySettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, com.android.settings.DISPLAY_SETTINGS, android.settings.DISPLAY_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH, com.android.settings.SHORTCUT`

- `com.android.settings.Settings$DeviceInfoSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.DEVICE_INFO_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.SettingsLicenseActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.settings.LICENSE`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.SettingsSafetyLegalActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.settings.SAFETY`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$ManageApplicationsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.APPLICATION_SETTINGS, android.settings.MANAGE_APPLICATIONS_SETTINGS, android.settings.MANAGE_ALL_APPLICATIONS_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH, com.android.settings.SHORTCUT`

- `com.android.settings.applications.InstalledAppDetailsTop`
  - type: `activity`
  - exported: `True`

- `com.android.settings.users.AppRestrictionsFragment$Activity`
  - type: `activity`
  - exported: `True`
  - filter 1 actions: `com.android.settings.APP_RESTRICTIONS`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$RunningServicesActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.MONKEY, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.Settings$StorageUseActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.intent.action.MANAGE_PACKAGE_STORAGE`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.MONKEY, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.Settings$NotificationStationActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT, com.android.settings.SHORTCUT`

- `com.android.settings.Settings$LocationSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.LOCATION_SOURCE_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH, com.android.settings.SHORTCUT`

- `com.android.settings.Settings$SecuritySettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.SECURITY_SETTINGS, android.credentials.UNLOCK`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.MonitoringCertInfoActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, com.android.settings.MONITORING_CERT_INFO`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$TrustedCredentialsSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, com.android.settings.TRUSTED_CREDENTIALS, com.android.settings.TRUSTED_CREDENTIALS_USER`
  - filter 1 categories: `android.intent.category.DEFAULT, com.android.settings.SHORTCUT`

- `com.android.settings.Settings$PrivacySettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.PRIVACY_SETTINGS, android.settings.BACKUP_AND_RESET_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.CredentialStorage`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `com.android.credentials.UNLOCK, com.android.credentials.INSTALL, com.android.credentials.RESET`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$DeviceAdminSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.IccLockSettings`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.Settings$AccessibilitySettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.ACCESSIBILITY_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH, com.android.settings.SHORTCUT`

- `com.android.settings.Settings$CaptioningSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.CAPTIONING_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$TextToSpeechSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, com.android.settings.TTS_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.deviceinfo.Status`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.mediatek.settings.deviceinfo.StatusGemini`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.mediatek.settings.deviceinfo.SoftwareUpdates`
  - type: `activity`
  - exported: `not-explicit`

- `com.mediatek.settings.deviceinfo.SimStatusGemini`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.mediatek.settings.deviceinfo.ImeiInfoGemini`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.Settings$StorageSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.INTERNAL_STORAGE_SETTINGS, android.settings.MEMORY_CARD_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.deviceinfo.MiscFilesHandler`
  - type: `activity`
  - exported: `not-explicit`

- `com.android.settings.MediaFormat`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `(none)`

- `com.android.settings.quicklaunch.QuickLaunchSettings`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.QUICK_LAUNCH_SETTINGS, com.android.settings.QUICK_LAUNCH_SETTINGS`
  - filter 1 categories: `android.intent.category.VOICE_LAUNCH, android.intent.category.DEFAULT`

- `com.android.settings.quicklaunch.BookmarkPicker`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.VOICE_LAUNCH`

- `com.android.settings.Settings$DevelopmentSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.APPLICATION_DEVELOPMENT_SETTINGS, com.android.settings.APPLICATION_DEVELOPMENT_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$PrintSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.ACTION_PRINT_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.Settings$PrintJobSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.settings.ACTION_PRINT_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT`
  - filter 1 data: `[{"host": "", "mimeType": "", "path": "", "scheme": "printjob"}]`

- `com.android.settings.AppPicker`
  - type: `activity`
  - exported: `not-explicit`

- `com.android.settings.Settings$UsbSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.STORAGE_USB_SETTINGS, com.android.settings.STORAGE_USB_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$NfcSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, mediatek.settings.NFC_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.bluetooth.BluetoothPairingDialog`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.bluetooth.device.action.PAIRING_REQUEST`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.bluetooth.RequestPermissionActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - permission: `android.permission.BLUETOOTH`
  - filter 1 actions: `android.bluetooth.adapter.action.REQUEST_DISCOVERABLE, android.bluetooth.adapter.action.REQUEST_ENABLE`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.wifi.WifiScanModeActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.net.wifi.action.REQUEST_SCAN_ALWAYS_AVAILABLE`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.bluetooth.RequestPermissionHelperActivity`
  - type: `activity`
  - exported: `not-explicit`
  - permission: `android.permission.BLUETOOTH`

- `com.android.settings.bluetooth.BluetoothPermissionActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - permission: `android.permission.BLUETOOTH_ADMIN`
  - filter 1 actions: `android.bluetooth.device.action.CONNECTION_ACCESS_REQUEST, android.bluetooth.device.action.CONNECTION_ACCESS_CANCEL`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$AndroidBeamSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.NFCSHARING_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$WifiDisplaySettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.WIFI_DISPLAY_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.DebugIntentSender`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEVELOPMENT_PREFERENCE`

- `com.android.settings.BatteryInfo`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEVELOPMENT_PREFERENCE, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.Display`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEVELOPMENT_PREFERENCE`

- `com.android.settings.RadioInfo`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEVELOPMENT_PREFERENCE`

- `com.android.settings.BandMode`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.TestingSettings`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.UsageStats`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEVELOPMENT_PREFERENCE`

- `com.android.settings.Settings$PowerUsageSummaryActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.intent.action.POWER_USAGE_SUMMARY`
  - filter 1 categories: `android.intent.category.DEFAULT, com.android.settings.SHORTCUT`

- `com.android.settings.Settings$AccountSyncSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.ACCOUNT_SYNC_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.accounts.SyncSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.SYNC_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.accounts.AddAccountSettings`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.ADD_ACCOUNT_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.accounts.ChooseAccountActivity`
  - type: `activity`
  - exported: `not-explicit`

- `com.android.settings.CryptKeeper`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.HOME, android.intent.category.DEFAULT`

- `com.android.settings.CryptKeeper.FadeToBlack`
  - type: `activity`
  - exported: `not-explicit`

- `com.android.settings.CryptKeeperConfirm.Blank`
  - type: `activity`
  - exported: `not-explicit`

- `com.android.settings.Settings$CryptKeeperSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.app.action.START_ENCRYPTION`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$DataUsageSummaryActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT, com.android.settings.SHORTCUT`

- `com.android.settings.Settings$DreamSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.DREAM_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT, com.android.settings.SHORTCUT`

- `com.android.settings.Settings$UserSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.USER_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$PaymentSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.NFC_PAYMENT_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.nfc.PaymentDefaultDialog`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.nfc.cardemulation.action.ACTION_CHANGE_DEFAULT`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.SmsDefaultDialog`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.provider.Telephony.ACTION_CHANGE_DEFAULT`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$NotificationAccessSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.ACTION_NOTIFICATION_LISTENER_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.RegulatoryInfoDisplayActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.settings.SHOW_REGULATORY_INFO`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.mediatek.lbs.AgpsNotifyDialog`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$HDMISettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.category.DEFAULT`

- `com.android.settings.Settings$WapPushSettings`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$SimDataRoamingSettings`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.mediatek.gemini.GeminiSIMTetherInfo`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.mediatek.gemini.GeminiSIMTetherAdd`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$SimManagementActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.GEMINI_MANAGEMENT, com.android.settings.SIM_MANAGEMENT_ACTIVITY`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.Settings$SimListEntranceActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, com.android.settings.SIM_LIST_ENTRANCE_ACTIVITY`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.mediatek.apn.TetherApnSettings`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$BeamShareHistoryActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, android.settings.BEAMPLUS_HISTORY`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.mediatek.lockscreensettings.LockScreenStyleSettings`
  - type: `activity`
  - exported: `not-explicit`

- `com.mediatek.gemini.SelectSimCardActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, com.mediatek.gemini.action.SELECT_SIM`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.mediatek.settings.SetupWizardForOobe`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `com.mediatek.settings.SETTINGS_SETUP_FOR_OOBE, android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.Settings$HotKnotSettingsActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN, mediatek.settings.HOTKNOT_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.wifi.WifiSettings`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$WifiSettingsActivity`

- `com.android.settings.wifi.WifiApSettings`
  - type: `activity-alias`
  - exported: `implicit-by-filter`
  - targetActivity: `com.android.settings.Settings`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.bluetooth.BluetoothSettings`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$BluetoothSettingsActivity`

- `com.android.settings.TetherSettings`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$TetherSettingsActivity`

- `com.android.settings.wifi.hotspot.TetherWifiSettings`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$TetherWifiSettingsActivity`

- `com.android.settings.LanguageSettings`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$InputMethodAndLanguageSettingsActivity`

- `com.android.settings.UserDictionarySettings`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$UserDictionarySettingsActivity`

- `com.android.settings.SoundSettings`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$SoundSettingsActivity`

- `com.android.settings.DisplaySettings`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$DisplaySettingsActivity`

- `com.android.settings.applications.ManageApplications`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$ManageApplicationsActivity`

- `com.android.settings.ManageApplications`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$ManageApplicationsActivity`

- `com.android.settings.RunningServices`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$ManageApplicationsActivity`

- `com.android.settings.applications.StorageUse`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$ManageApplicationsActivity`

- `com.android.settings.applications.InstalledAppDetails`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.applications.InstalledAppDetailsTop`
  - filter 1 actions: `android.settings.APPLICATION_DETAILS_SETTINGS`
  - filter 1 categories: `android.intent.category.DEFAULT`
  - filter 1 data: `[{"host": "", "mimeType": "", "path": "", "scheme": "package"}]`

- `com.android.settings.SecuritySettings`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$SecuritySettingsActivity`

- `com.android.settings.DeviceAdminSettings`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$DeviceAdminSettingsActivity`

- `com.android.settings.DevelopmentSettings`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$DevelopmentSettingsActivity`

- `com.android.settings.UsbSettings`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$DevelopmentSettingsActivity`

- `com.android.settings.ProxySelector`
  - type: `activity-alias`
  - exported: `implicit-by-filter`
  - targetActivity: `com.android.settings.Settings`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.VOICE_LAUNCH`

- `com.android.settings.fuelgauge.PowerUsageSummary`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$PowerUsageSummaryActivity`

- `com.android.settings.HDMISettings`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$HDMISettingsActivity`

- `com.android.settings.gemini.WapPushSettings`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$WapPushSettings`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.gemini.SimDataRoamingSettings`
  - type: `activity-alias`
  - exported: `True`
  - targetActivity: `com.android.settings.Settings$SimDataRoamingSettings`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.inputmethod.InputMethodDialogReceiver`
  - type: `receiver`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.settings.SHOW_INPUT_METHOD_PICKER`
  - filter 1 categories: `(none)`

- `com.android.settings.bluetooth.BluetoothDiscoveryReceiver`
  - type: `receiver`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.bluetooth.adapter.action.DISCOVERY_STARTED, android.bluetooth.adapter.action.DISCOVERY_FINISHED`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.bluetooth.DockEventReceiver`
  - type: `receiver`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.DOCK_EVENT, android.bluetooth.adapter.action.STATE_CHANGED, android.bluetooth.headset.action.STATE_CHANGED, android.bluetooth.a2dp.action.SINK_STATE_CHANGED`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.android.settings.bluetooth.BluetoothPairingRequest`
  - type: `receiver`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.bluetooth.device.action.PAIRING_REQUEST, android.bluetooth.device.action.PAIRING_CANCEL, android.bluetooth.device.action.BOND_STATE_CHANGED`
  - filter 1 categories: `(none)`

- `com.android.settings.bluetooth.BluetoothPermissionRequest`
  - type: `receiver`
  - exported: `implicit-by-filter`
  - permission: `android.permission.BLUETOOTH_ADMIN`
  - filter 1 actions: `android.bluetooth.device.action.CONNECTION_ACCESS_REQUEST, android.bluetooth.device.action.CONNECTION_ACCESS_CANCEL`
  - filter 1 categories: `(none)`

- `com.android.settings.TestingSettingsBroadcastReceiver`
  - type: `receiver`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.provider.Telephony.SECRET_CODE`
  - filter 1 categories: `(none)`
  - filter 1 data: `[{"host": "4636", "mimeType": "", "path": "", "scheme": "android_secret_code"}]`

- `com.android.settings.widget.SettingsAppWidgetProvider`
  - type: `receiver`
  - exported: `False`
  - filter 1 actions: `android.appwidget.action.APPWIDGET_UPDATE, android.appwidget.action.APPWIDGET_ENABLED, android.appwidget.action.APPWIDGET_DISABLED, android.net.wifi.WIFI_STATE_CHANGED, android.net.conn.BACKGROUND_DATA_SETTING_CHANGED, android.bluetooth.adapter.action.STATE_CHANGED, android.location.MODE_CHANGED, com.android.sync.SYNC_CONN_STATUS_CHANGED`
  - filter 1 categories: `(none)`

- `com.android.settings.bluetooth.BluetoothDiscoverableTimeoutReceiver`
  - type: `receiver`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.bluetooth.intent.DISCOVERABLE_TIMEOUT`
  - filter 1 categories: `(none)`

- `com.android.settings.users.ProfileUpdateReceiver`
  - type: `receiver`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.provider.Contacts.PROFILE_CHANGED`
  - filter 1 categories: `(none)`

- `com.mediatek.lbs.LbsReceiver`
  - type: `receiver`
  - exported: `implicit-by-filter`
  - filter 1 actions: `com.mediatek.agps.OMACP_UPDATED, com.mediatek.omacp.capability`
  - filter 1 categories: `(none)`
  - filter 2 actions: `com.mediatek.omacp.settings`
  - filter 2 categories: `(none)`
  - filter 2 data: `[{"host": "", "mimeType": "application/com.mediatek.omacp-ap0004", "path": "", "scheme": ""}]`

- `com.mediatek.settings.RestoreRotationReceiver`
  - type: `receiver`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.BOOT_COMPLETED, android.intent.action.ACTION_BOOT_IPO`
  - filter 1 categories: `(none)`

- `com.mediatek.apn.OmacpApnReceiver`
  - type: `receiver`
  - exported: `implicit-by-filter`
  - filter 1 actions: `com.mediatek.omacp.settings`
  - filter 1 categories: `(none)`
  - filter 1 data: `[{"host": "", "mimeType": "application/com.mediatek.omacp-apn", "path": "", "scheme": ""}]`

- `com.mediatek.thememanager.ThemeReceiver`
  - type: `receiver`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.PACKAGE_ADDED, android.intent.action.PACKAGE_REMOVED`
  - filter 1 categories: `(none)`
  - filter 1 data: `[{"host": "", "mimeType": "", "path": "", "scheme": "package"}]`

- `com.android.settings.bluetooth.DockService`
  - type: `service`
  - exported: `not-explicit`

- `android.support.v4.content.FileProvider`
  - type: `provider`
  - exported: `False`

### FileManager (`com.mediatek.filemanager`)

- `com.mediatek.filemanager.FileManagerOperationActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.LAUNCHER`

- `com.mediatek.filemanager.FileManagerSearchActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.SEARCH`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.mediatek.filemanager.FileManagerSelectPathActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `com.mediatek.filemanager.DOWNLOAD_LOCATION`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.mediatek.filemanager.FileManagerSelectFileActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `com.mediatek.filemanager.ADD_FILE`
  - filter 1 categories: `android.intent.category.DEFAULT, android.intent.category.OPENABLE`

- `com.mediatek.filemanager.service.FileManagerService`
  - type: `service`
  - exported: `implicit-by-filter`
  - filter 1 actions: `com.mediatek.filemanager.service.FileManagerService`
  - filter 1 categories: `(none)`

### PackageInstaller (`com.android.packageinstaller`)

- `com.android.packageinstaller.PackageInstallerActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.VIEW, android.intent.action.INSTALL_PACKAGE`
  - filter 1 categories: `android.intent.category.DEFAULT`
  - filter 1 data: `[{"host": "", "mimeType": "", "path": "", "scheme": "content"}, {"host": "", "mimeType": "", "path": "", "scheme": "file"}, {"host": "", "mimeType": "application/vnd.android.package-archive", "path": "", "scheme": ""}]`
  - filter 2 actions: `android.intent.action.INSTALL_PACKAGE`
  - filter 2 categories: `android.intent.category.DEFAULT`
  - filter 2 data: `[{"host": "", "mimeType": "", "path": "", "scheme": "file"}, {"host": "", "mimeType": "", "path": "", "scheme": "package"}]`

- `com.android.packageinstaller.InstallAppProgress`
  - type: `activity`
  - exported: `not-explicit`

- `com.android.packageinstaller.UninstallerActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.intent.action.DELETE, android.intent.action.UNINSTALL_PACKAGE`
  - filter 1 categories: `android.intent.category.DEFAULT`
  - filter 1 data: `[{"host": "", "mimeType": "", "path": "", "scheme": "package"}]`

- `com.android.packageinstaller.UninstallAppProgress`
  - type: `activity`
  - exported: `not-explicit`

- `com.android.packageinstaller.GrantActivity`
  - type: `activity`
  - exported: `implicit-by-filter`
  - filter 1 actions: `android.content.pm.action.REQUEST_PERMISSION`
  - filter 1 categories: `android.intent.category.DEFAULT`

### MyLauncher (`com.innioasis.y2`)

- `com.innioasis.y1.activity.SplashActivity`
  - type: `activity`
  - exported: `True`
  - filter 1 actions: `android.intent.action.MAIN`
  - filter 1 categories: `android.intent.category.HOME, android.intent.category.DEFAULT, android.intent.category.LAUNCHER`

- `com.innioasis.y1.activity.MainActivity`
  - type: `activity`
  - exported: `True`
  - filter 1 actions: `com.innioasis.y1.app.ACTION_OPEN_MAIN`
  - filter 1 categories: `android.intent.category.DEFAULT`

- `com.innioasis.y1.fm.FMMainActivity`
  - type: `activity`
  - exported: `False`

- `com.innioasis.y1.settings.language.SetLanguageActivity`
  - type: `activity`
  - exported: `False`

- `com.innioasis.y1.settings.language.LanguageActivity`
  - type: `activity`
  - exported: `False`

- `com.innioasis.y1.settings.theme.ThemeListActivity`
  - type: `activity`
  - exported: `False`

- `com.innioasis.y1.settings.brightness.BrightnessActivity`
  - type: `activity`
  - exported: `False`

- `com.innioasis.y1.settings.wallpapaer.WallpaperListActivity`
  - type: `activity`
  - exported: `False`

- `com.innioasis.y1.settings.wallpapaer.WallpaperActivity`
  - type: `activity`
  - exported: `False`

- `com.innioasis.y1.settings.date.DateTwoLevelActivity`
  - type: `activity`
  - exported: `False`

- `com.innioasis.y1.settings.date.DateOneLevelActivity`
  - type: `activity`
  - exported: `False`

- `com.innioasis.y1.settings.about.AboutActivity`
  - type: `activity`
  - exported: `False`

- `com.innioasis.y1.settings.screenOffKey.ScreenOffKeySwitchActivity`
  - type: `activity`
  - exported: `False`

- `com.innioasis.y1.settings.SettingActivity`
  - type: `activity`
  - exported: `False`

- `com.innioasis.filemanager.ui.FileManagerCopyActivity`
  - type: `activity`
  - exported: `False`

- `com.innioasis.filemanager.ui.FileManagerListActivity`
  - type: `activity`
  - exported: `False`

- `com.innioasis.filemanager.ui.FileManagerSettingsActivity`
  - type: `activity`
  - exported: `False`

- `com.innioasis.filemanager.ui.FileManagerActivity`
  - type: `activity`
  - exported: `not-explicit`

- `com.innioasis.y1.music.ui.audiobook.AudiobookMainActivity`
  - type: `activity`
  - exported: `not-explicit`

- `com.innioasis.y1.music.ui.music.FilesActivity`
  - type: `activity`
  - exported: `not-explicit`

- `com.innioasis.y1.music.ui.music.MusicMainActivity`
  - type: `activity`
  - exported: `not-explicit`

- `com.innioasis.y1.music.ui.settings.MusicSettingsActivity`
  - type: `activity`
  - exported: `not-explicit`

- `com.innioasis.y1.music.ui.settings.m3u.ExportM3UActivity`
  - type: `activity`
  - exported: `not-explicit`

- `com.innioasis.y1.music.ui.settings.m3u.FilePickerActivity`
  - type: `activity`
  - exported: `not-explicit`

- `com.innioasis.y1.music.ui.settings.m3u.ImportM3uActivity`
  - type: `activity`
  - exported: `not-explicit`

- `com.innioasis.y1.music.ui.settings.m3u.MatchM3uActivity`
  - type: `activity`
  - exported: `not-explicit`

- `com.innioasis.y1.video.setting.VideoSettingsActivity`
  - type: `activity`
  - exported: `not-explicit`

- `com.innioasis.y1.video.setting.VideoKeySettingsActivity`
  - type: `activity`
  - exported: `not-explicit`

- `com.innioasis.y1.ebook.ui.main.MainActivity`
  - type: `activity`
  - exported: `False`

- `com.blankj.utilcode.util.UtilsTransActivity4MainProcess`
  - type: `activity`
  - exported: `False`

- `com.innioasis.y1.receiver.SDReceiver`
  - type: `receiver`
  - exported: `True`
  - filter 1 actions: `android.intent.action.MEDIA_MOUNTED, android.intent.action.MEDIA_REMOVED, android.intent.action.MEDIA_UNMOUNTED, android.intent.action.MEDIA_UNMOUNTABLE`
  - filter 1 categories: `(none)`
  - filter 1 data: `[{"host": "", "mimeType": "", "path": "", "scheme": "file"}]`

- `com.innioasis.y1.settings.receiver.AutoShutdownReceiver`
  - type: `receiver`
  - exported: `True`
  - filter 1 actions: `com.innioasis.AUTO_SHUTDOWN`
  - filter 1 categories: `(none)`

- `androidx.profileinstaller.ProfileInstallReceiver`
  - type: `receiver`
  - exported: `True`
  - permission: `android.permission.DUMP`
  - filter 1 actions: `androidx.profileinstaller.action.INSTALL_PROFILE`
  - filter 1 categories: `(none)`
  - filter 2 actions: `androidx.profileinstaller.action.SKIP_FILE`
  - filter 2 categories: `(none)`
  - filter 3 actions: `androidx.profileinstaller.action.SAVE_PROFILE`
  - filter 3 categories: `(none)`
  - filter 4 actions: `androidx.profileinstaller.action.BENCHMARK_OPERATION`
  - filter 4 categories: `(none)`

- `com.blankj.utilcode.util.UtilsFileProvider`
  - type: `provider`
  - exported: `False`

## Interpretation

- `PackageInstaller` and Android `Settings` expose useful activities, but stock UI reachability remains unproven.
- Standalone MediaTek `FileManagerOperationActivity` is launcher-addressable by manifest, but the visible stock Y2 file manager appears to be the Innioasis launcher-integrated browser.
- `MyLauncher` owns the visible stock UI and has system privileges, but its manifest does not expose the internal file-manager/settings screens as normal external launch targets.
- Without ADB or another activity launcher, these exported entries are useful clues, not a complete install path.
