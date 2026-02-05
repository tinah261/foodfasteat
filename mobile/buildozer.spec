[app]

# Titre de l'application
title = Food Delivery

# Nom du package (doit être unique)
package.name = fooddelivery

# Domaine du package (utilisé avec package.name)
package.domain = mg.fooddelivery

# Fichier source de l'application
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,ttf

# Fichier source principal
source.main = main.py

# Version de l'application
version = 1.0.0

# Exigences Python (modules pip)
requirements = python3,kivy==2.3.0,kivymd==1.1.1,requests,websocket-client,plyer,certifi

# Orientation de l'écran (portrait, landscape, all)
orientation = portrait

# Chemin vers les icônes
icon.filename = assets/images/icon.png

# Écran de démarrage (presplash)
#presplash.filename = assets/images/presplash.png

# Permissions Android
android.permissions = INTERNET,ACCESS_NETWORK_STATE,ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION,VIBRATE,CAMERA,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE

# Services Android
#android.services = ServiceName:path/to/service.py

# API Android (minimum et cible)
android.api = 31
android.minapi = 21
android.ndk = 25b

# Architecture (armeabi-v7a, arm64-v8a, x86, x86_64)
android.archs = arm64-v8a,armeabi-v7a

# Accepter la licence SDK
android.accept_sdk_license = True

# Thème Android
#android.theme = "@android:style/Theme.NoTitleBar"

# Métadonnées
android.meta_data = com.google.android.geo.API_KEY=YOUR_GOOGLE_MAPS_API_KEY

# Configuration de débogage
# log_level = 2
# warn_on_root = 1

[buildozer]

# Niveau de log (0 = erreur, 1 = info, 2 = debug)
log_level = 2

# Afficher les warnings
warn_on_root = 1

# Répertoire de build
build_dir = ./.buildozer

# Répertoire de binaires
bin_dir = ./bin