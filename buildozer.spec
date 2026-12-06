[app]
title = MyEventNotifier
package.name = myeventnotifier
package.domain = org.test
source.dir = .
version = 0.1
requirements = python3==3.13.9,hostpython3==3.13.9,kivy,plyer@git+https://github.com/kivy/plyer.git@master,pyjnius==1.9.0,android
icon.filename = icon.png
android.permissions = POST_NOTIFICATIONS, SCHEDULE_EXACT_ALARM
android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.add_src = java_src
android.build_tools_version = 30.0.3
p4a.branch = 2024.01.21
orientation = portrait

[buildozer]
log_level = 2
build.jobs = 4