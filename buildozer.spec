[app]
title = MyEventNotifier
package.name = myeventnotifier
package.domain = org.test
source.dir = .
version = 0.1
requirements = python3==3.11.9,hostpython3==3.11.9,kivy==2.3.1,cython==3.1.2,filetype,requests,plyer@git+https://github.com/kivy/plyer.git@master,pyjnius==1.7.0,android,liblzma
icon.filename = icon.png
android.permissions = POST_NOTIFICATIONS, SCHEDULE_EXACT_ALARM, USE_EXACT_ALARM, WAKE_LOCK, REQUEST_IGNORE_BATTERY_OPTIMIZATIONS
android.api = 33
android.minapi = 21
android.ndk = 26b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.add_src = java_scr
android.build_tools_version = 30.0.3
android.extra_manifest_application_xml = AndroidManifest.tmpl.xml
android.enable_androidx = True
android.gradle_dependencies = androidx.core:core:1.6.0
p4a.branch = develop
orientation = portrait

[buildozer]
log_level = 2
build.jobs = 2
