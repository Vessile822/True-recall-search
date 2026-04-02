@echo off
title OpenClaw True-Recall Watcher (Multi-Agent)
echo ===================================================
echo OpenClaw True-Recall Watcher (Skill Version)
echo Powered by Qdrant (NAS / Local)
echo ===================================================

cd /d "%~dp0scripts"

:: -------------- Configuration --------------
:: NAS (Server) settings
set QDRANT_URL=http://192.168.0.163:6333
:: Local PC settings
set OLLAMA_URL=http://127.0.0.1:11434
set EMBEDDING_MODEL=snowflake-arctic-embed2
:: -------------------------------------------

set "PYTHONIOENCODING=utf-8"

echo [Info] Ensure Python requests module is installed...
python -m pip install requests -q

echo.
echo [Info] Scanning for OpenClaw Agents...
echo.

:: Automatically detect all agents in the OpenClaw directory
for /d %%A in ("%USERPROFILE%\.openclaw\agents\*") do (
    if exist "%%A\sessions" (
        echo [OK] Starting background watcher for agent: %%~nxA
        set "AGENT_ID=%%~nxA"
        set "OPENCLAW_SESSIONS_DIR=%%A\sessions"
        
        start /B python realtime_qdrant_watcher.py
        
        timeout /t 1 /nobreak >nul
    )
)

echo.
echo ===================================================
echo [SUCCESS] Watchers are running!
echo Please keep this window OPEN (you can minimize it).
echo Do NOT close this window, or TrueRecall will stop.
echo ===================================================
pause
