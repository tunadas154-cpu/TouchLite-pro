[app]

# Title of your application
title = TouchLite Pro Max

# Package name
package.name = touchlitepro

# Package domain (needed for android/ios packaging)
package.domain = org.touchlite

# Source code where the main.py live
source.dir = .

# Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas

# Application versioning
version = 1.0

# Application requirements
requirements = python3,kivy==2.3.0,pyjnius,android

# Supported orientation (one of landscape, sensorLandscape, portrait, all)
orientation = portrait

# Indicate if the application should be fullscreen or not
fullscreen = 0

# Android specific
android.permissions = INTERNET,SYSTEM_ALERT_WINDOW,WAKE_LOCK,FOREGROUND_SERVICE

# Target Android API, should be as high as possible.
android.api = 33

# Minimum API your APK will support.
android.minapi = 21

# Android NDK version to use
android.ndk = 25b

# Enable AndroidX support
android.enable_androidx = True

# Accept SDK license automatically
android.accept_sdk_license = True

# Architectures to build for
android.archs = arm64-v8a,armeabi-v7a

# Allow backup
android.allow_backup = True

[buildozer]

# Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 0
