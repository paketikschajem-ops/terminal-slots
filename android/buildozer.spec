[app]

title = Terminal Slots
package.name = terminalslots
package.domain = org.paketikschajem

source.dir = .
source.include_exts = py,kv,png,jpg,atlas,txt
version = 1.0.0

requirements = python3,kivy
orientation = portrait
fullscreen = 0

[buildozer]

log_level = 2
warn_on_root = 1

android.api = 35
android.minapi = 23
android.ndk = 25b
android.archs = arm64-v8a
android.accept_sdk_license = True
p4a.bootstrap = sdl2
