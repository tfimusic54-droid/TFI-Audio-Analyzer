[app]
title = TFI Audio Analyzer
package.name = tfiaudioanalyzer
package.domain = org.facebook3127
source.dir = .
source.include_exts = py,kv,png,jpg,atlas
version = 1.0.0
requirements = python3,kivy,numpy,pyjnius
orientation = portrait
fullscreen = 0
android.permissions = RECORD_AUDIO
android.api = 35
android.minapi = 23
android.ndk = 27b
android.archs = arm64-v8a
android.accept_sdk_license = True
p4a.branch = master

[buildozer]
log_level = 2
warn_on_root = 1
