[app]
title = MyEventNotifier
package.name = myeventnotifier
package.domain = org.test
source.dir = .
version = 0.1
requirements = python3==3.11.9,hostpython3==3.11.9,kivy==2.3.1,filetype,requests,plyer@git+https://github.com/kivy/plyer.git@master,pyjnius==1.6.1,android,liblzma
icon.filename = icon.png
android.permissions = POST_NOTIFICATIONS, SCHEDULE_EXACT_ALARM
android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.add_src = java_src
android.build_tools_version = 30.0.3
android.gradle_dependencies = androidx.core:core:1.10.1
android.extra_manifest_xml = <receiver android:name="org.test.myeventnotifier.AlarmReceiver" android:exported="false"/>
p4a.branch = v2024.01.21
orientation = portrait

[buildozer]
log_level = 2
build.jobs = 2
