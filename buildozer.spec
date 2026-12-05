[app]
title = MyEventNotifier
package.name = myeventnotifier
package.domain = org.test
source.dir = .
version = 0.1
requirements = python3,kivy,plyer@git+https://github.com/kivy/plyer.git@master,pyjnius,android
icon.filename = icon.png
android.permissions = POST_NOTIFICATIONS, SCHEDULE_EXACT_ALARM
android.api = 33
android.minapi = 21
android.ndk = 29
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.add_src = java_src
android.build_tools_version = 33.0.2
p4a.branch = develop
orientation = portrait

[buildozer]
log_level = 2
build.jobs = 4
