@echo off
title OWASP Juice Shop
cd /d "C:\Users\alosh\Desktop\DEPI GP\juice-shop\juice-shop_20.4.0-SNAPSHOT"
"C:\Users\alosh\Desktop\DEPI GP\nodejs\node.exe" --experimental-require-module build/app.js
pause
