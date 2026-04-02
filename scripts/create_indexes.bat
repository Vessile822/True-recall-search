@echo off
title Qdrant Index Creator
echo ===================================================
echo true-recall-search: Creating Qdrant Payload Indexes
echo ===================================================

:: Configuration
set QDRANT_URL=http://192.168.0.163:6333
set COLLECTION=memories_tr

echo [1/3] Creating agent_id index...
curl -X PUT "%QDRANT_URL%/collections/%COLLECTION%/index" -H "Content-Type: application/json" -d "{\"field_name\": \"agent_id\", \"field_schema\": \"keyword\"}"
echo.

echo [2/3] Creating role index...
curl -X PUT "%QDRANT_URL%/collections/%COLLECTION%/index" -H "Content-Type: application/json" -d "{\"field_name\": \"role\", \"field_schema\": \"keyword\"}"
echo.

echo [3/3] Creating timestamp index...
curl -X PUT "%QDRANT_URL%/collections/%COLLECTION%/index" -H "Content-Type: application/json" -d "{\"field_name\": \"timestamp\", \"field_schema\": \"datetime\"}"
echo.

echo.
echo ===================================================
echo [SUCCESS] Indexes have been created!
echo You can now close this window.
echo ===================================================
pause
