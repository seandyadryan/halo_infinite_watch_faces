plugins {
    id("com.android.application")
}
android {
    namespace = "com.deploydulupulangnanti.haloinfinite.watchface"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.deploydulupulangnanti.haloinfinite"
        minSdk = 33
        targetSdk = 35
        versionCode = 101
        versionName = "1.0.0"
    }
    // Keep the Watch Face Format package resource-only, including its debug APK.
    buildTypes {
        debug { isMinifyEnabled = true }
        release { isMinifyEnabled = true }
    }
}
apply(from = rootProject.file("gradle/release-signing.gradle"))
