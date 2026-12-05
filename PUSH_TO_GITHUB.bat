@echo off
chcp 65001 >nul
color 0A
title GitHub ga Push qilish

cls
echo ═══════════════════════════════════════════════════════════
echo   GITHUB GA PUSH QILISH
echo ═══════════════════════════════════════════════════════════
echo.
echo 📋 O'zgarishlar:
echo    ✓ QR kod → ecoulash.uz
echo    ✓ Tugma URL → ecoulash.uz
echo.
echo ═══════════════════════════════════════════════════════════
echo.

cd /d d:\salom\ecoulash-bot
set GIT=C:\Users\usr\AppData\Local\Temp\PortableGit\bin\git.exe

echo 🔄 GitHub ga push qilinmoqda...
echo.
echo ⚠️  Username va password so'ralsa:
echo    Username: detpolm-beep
echo    Password: GitHub Personal Access Token
echo             (https://github.com/settings/tokens dan oling)
echo.

"%GIT%" push -u origin main

echo.
if %ERRORLEVEL% EQU 0 (
    echo ═══════════════════════════════════════════════════════════
    echo   ✅ MUVAFFAQIYATLI YUKLANDI!
    echo ═══════════════════════════════════════════════════════════
    echo.
    echo 🚀 Railway avtomatik deploy boshlaydi
    echo    2-3 daqiqada bot yangilanadi
    echo.
    echo ✅ QR kod: ecoulash.uz ga yo'naltiriladi
    echo ✅ Tugma: ecoulash.uz ni ochadi
    echo.
) else (
    echo ═══════════════════════════════════════════════════════════
    echo   ❌ XATOLIK!
    echo ═══════════════════════════════════════════════════════════
    echo.
    echo 📝 GitHub Personal Access Token yarating:
    echo    1. https://github.com/settings/tokens
    echo    2. "Generate new token (classic)"
    echo    3. Scopes: faqat "repo" ✓
    echo    4. Token ni nusxalang
    echo    5. Bu dasturni qayta ishga tushiring
    echo.
)

echo ═══════════════════════════════════════════════════════════
pause
