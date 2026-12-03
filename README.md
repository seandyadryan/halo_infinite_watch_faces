# Orbital Shift

Orbital Shift is a Wear OS watch face with four original expedition characters, a digital clock and a dark instrument-panel layout. The Android companion previews the designs and shows installation instructions.

| Module | Package | Minimum | Target | Version code |
| --- | --- | --- | --- | --- |
| `mobile` | `com.deploydulupulangnanti.haloinfinite` | Android 11 / API 30 | API 36 | 100 |
| `watchface` | `com.deploydulupulangnanti.haloinfinite` | Wear OS 4 / API 33 | API 35 | 101 |

The companion is written in Kotlin and Jetpack Compose. The resource-only WFF v1 package runs directly in Wear OS, including the Wear OS 5 platform that shipped on Galaxy Watch7. The two modules are packaged separately for the mobile and dedicated Wear OS Play tracks. The references informed the circular HUD layout. The commercial build ships Aegis, Tidal, Cinder and Vesper as original designs. Microsoft's published fan-content rules do not grant commercial Halo usage.

## Build

Use Android SDK Platform 36 and JDK 21 with the included Gradle wrapper.

```powershell
.\gradlew.bat :mobile:assembleDebug :watchface:assembleDebug :mobile:lintDebug :watchface:lintDebug
```

Install each APK only on its intended device. To activate the face in a Wear OS 5 development emulator, use the picker or the following debug broadcast.

```powershell
adb -s emulator-5554 install -r watchface/build/outputs/apk/debug/watchface-debug.apk
adb -s emulator-5554 shell am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId com.deploydulupulangnanti.haloinfinite
```

On the watch, touch and hold the face, open **Customize**, and select a character. The clock respects the watch's hour format. The battery and step gauges reflect on-device values. The ambient dial displays the time and short date.

## Sign locally

`D:\KEYSTORE\haloinfinite.jks` is the local upload keystore. Set the key path and enter the password interactively. The alias is `haloinfinite`. Store the original upload key securely when enrolling in Play App Signing.

```powershell
$env:ORBITAL_KEYSTORE = 'D:/KEYSTORE/haloinfinite.jks'
$env:ORBITAL_KEY_PASSWORD = Read-Host -MaskInput 'Upload key password'
try {
    .\gradlew.bat :mobile:bundleRelease :watchface:bundleRelease
} finally {
    Remove-Item Env:ORBITAL_KEY_PASSWORD
    Remove-Item Env:ORBITAL_KEYSTORE
}
```

Upload the two locally signed bundles to their respective tracks. The GitHub-hosted action is manual and publishes the privacy page after building, linting, and checking the watch face. Its bundle artifacts are unsigned.

## Play Store materials

- [Listing and release copy](store/listing-en-US.md)
- [Store assets and file map](store/README.md)
- [Privacy policy source](docs/index.html)
- [Public privacy policy](https://seandyadryan.github.io/halo_infinite_watch_faces/)
- [Character illustration source](art/portraits/README.md)
