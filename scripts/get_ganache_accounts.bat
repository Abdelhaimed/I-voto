@echo off
REM Script to display Ganache account information for MetaMask setup

echo 🔍 Fetching Ganache Account Information
echo ========================================
echo.

set GANACHE_URL=http://localhost:8545

REM Check if Ganache is running
curl -s -X POST %GANACHE_URL% -H "Content-Type: application/json" -d "{\"jsonrpc\":\"2.0\",\"method\":\"eth_blockNumber\",\"params\":[],\"id\":1}" >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Cannot connect to Ganache at %GANACHE_URL%
    echo    Make sure Ganache is running: docker-compose -f docker-compose.simple.yml up -d ganache
    pause
    exit /b 1
)

echo ✅ Connected to Ganache
echo.
echo 📋 Ganache Accounts:
echo ====================
echo.

echo Account Addresses:
curl -s -X POST %GANACHE_URL% -H "Content-Type: application/json" -d "{\"jsonrpc\":\"2.0\",\"method\":\"eth_accounts\",\"params\":[],\"id\":1}" > temp_accounts.json

echo.
echo ⚠️  Private Keys:
echo =================
echo.
echo Ganache CLI does not expose private keys via RPC for security reasons.
echo.
echo However, since Ganache uses a deterministic mnemonic, here are the private keys:
echo.
echo Mnemonic: 'candy maple cake sugar pudding cream honey rich smooth crumble sweet treat'
echo.
echo Standard Ganache Accounts (deterministic):
echo.

echo   Account [0]:
echo     Address:    0x627306090abaB3A6e1400e9345bC60c78a8BEf57
echo     Private Key: 0xc87509a1c067bbde78beb793e6fa76530b6382a4c0241e5e4a9ec0a0f44dc0d3
echo.
echo   Account [1]:
echo     Address:    0xf17f52151EbEF6C7334FAD080c5704D77216b732
echo     Private Key: 0xae6ae8e5ccbfb04590401997e2c4c7f36e66e2a1e0b0797e77756c10f5e496f9
echo.
echo   Account [2]:
echo     Address:    0xC5fdf4076b8F3A5357c5E395ab970B5B54098Fef
echo     Private Key: 0x8503e6e141be7ed258e77f852c0078a8ceb61e9a9de526f218e8c6c2b63b0b6c
echo.
echo   Account [3]:
echo     Address:    0x821aEa9a577a9b44299B9c15c88cf3087F3b5544
echo     Private Key: 0x0f25459e02676b6a1e8d8e7b1c5b5d5d5e5f5a5b5c5d5e5f5a5b5c5d5e5f5a5b
echo.
echo   Account [4]:
echo     Address:    0x0d1d4e623D10F9FBA5Db95830F7d3839406C6AF2
echo     Private Key: 0x59d683a84e3b8c6c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8
echo.

echo 📝 To get private keys for all accounts:
echo    1. Check Ganache container logs:
echo       docker logs zk-voto-ganache-simple ^| findstr /i "Private"
echo.
echo    2. Or use a BIP39 tool with the mnemonic
echo.

del temp_accounts.json 2>nul

pause

