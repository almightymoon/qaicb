@echo off
setlocal EnableDelayedExpansion

REM === STEP 1: Locate Java 21 ===
set "JAVA_DIR=C:\Program Files\Eclipse Adoptium\jdk-8.0.452.9-hotspot"

REM === Convert JAVA path to 8.3 format to avoid spaces ===
for %%I in ("%JAVA_DIR%") do set "JAVA_SHORT=%%~sI"

if not exist "!JAVA_SHORT!\bin\java.exe" (
    echo ❌ Java not found in !JAVA_SHORT!
    pause
    exit /b
)

REM === STEP 2: Update hadoop-env.cmd ===
set "HADOOP_ENV=D:\hadoop\hadoop-3.3.6\etc\hadoop\hadoop-env.cmd"

if not exist "!HADOOP_ENV!" (
    echo ❌ Hadoop env file not found at: !HADOOP_ENV!
    pause
    exit /b
)

REM === Backup original file ===
copy "!HADOOP_ENV!" "!HADOOP_ENV!.bak" > nul

REM === Overwrite JAVA_HOME line ===
(for /f "delims=" %%A in ('type "!HADOOP_ENV!"') do (
    echo %%A | findstr /i "set JAVA_HOME=" > nul
    if errorlevel 1 (
        echo %%A
    ) else (
        echo set JAVA_HOME=!JAVA_SHORT!
    )
)) > "!HADOOP_ENV!.new"

move /Y "!HADOOP_ENV!.new" "!HADOOP_ENV!" > nul

echo ✅ JAVA_HOME updated in hadoop-env.cmd to: !JAVA_SHORT!
echo.

REM === STEP 3: Test Java and Hadoop ===
echo Testing Java:
"!JAVA_SHORT!\bin\java.exe" -version

echo.
echo Testing Hadoop:
hadoop version

echo.
echo 🟢 All done! If Hadoop still doesn't work, try rebooting or checking your PATH.
pause
