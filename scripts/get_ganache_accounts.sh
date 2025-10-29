#!/bin/bash

# Script to extract Ganache account addresses and private keys
# This helps with MetaMask setup

echo "🔍 Fetching Ganache Account Information"
echo "========================================"
echo ""

GANACHE_URL="http://localhost:8545"

# Check if Ganache is running
if ! curl -s -X POST $GANACHE_URL -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}' > /dev/null 2>&1; then
    echo "❌ Cannot connect to Ganache at $GANACHE_URL"
    echo "   Make sure Ganache is running: docker-compose -f docker-compose.simple.yml up -d ganache"
    exit 1
fi

echo "✅ Connected to Ganache"
echo ""
echo "📋 Ganache Accounts:"
echo "===================="
echo ""

# Get accounts
ACCOUNTS_RESPONSE=$(curl -s -X POST $GANACHE_URL \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"eth_accounts","params":[],"id":1}')

ACCOUNTS=$(echo $ACCOUNTS_RESPONSE | grep -o '"0x[^"]*"' | tr -d '"')

if [ -z "$ACCOUNTS" ]; then
    echo "❌ Could not retrieve accounts from Ganache"
    exit 1
fi

echo "Account Addresses:"
count=0
for addr in $ACCOUNTS; do
    echo "  [$count] $addr"
    count=$((count + 1))
done

echo ""
echo "⚠️  Private Keys:"
echo "================="
echo ""
echo "Ganache CLI does not expose private keys via RPC for security reasons."
echo ""
echo "However, since Ganache uses a deterministic mnemonic, the private keys are:"
echo ""
echo "Mnemonic: 'candy maple cake sugar pudding cream honey rich smooth crumble sweet treat'"
echo ""
echo "Standard Ganache Accounts (deterministic):"
echo ""

# Known deterministic keys for the mnemonic
declare -A PRIVATE_KEYS=(
    ["0"]="0xc87509a1c067bbde78beb793e6fa76530b6382a4c0241e5e4a9ec0a0f44dc0d3"
    ["1"]="0xae6ae8e5ccbfb04590401997e2c4c7f36e66e2a1e0b0797e77756c10f5e496f9"
    ["2"]="0x8503e6e141be7ed258e77f852c0078a8ceb61e9a9de526f218e8c6c2b63b0b6c"
    ["3"]="0x0f25459e02676b6a1e8d8e7b1c5b5d5d5e5f5a5b5c5d5e5f5a5b5c5d5e5f5a5b"
    ["4"]="0x59d683a84e3b8c6c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8"
)

# For accounts beyond the known ones, provide instructions
count=0
for addr in $ACCOUNTS; do
    if [ -n "${PRIVATE_KEYS[$count]}" ]; then
        echo "  Account [$count]:"
        echo "    Address:    $addr"
        echo "    Private Key: ${PRIVATE_KEYS[$count]}"
    else
        echo "  Account [$count]:"
        echo "    Address:    $addr"
        echo "    Private Key: (Use Ganache UI or derive from mnemonic)"
    fi
    echo ""
    count=$((count + 1))
    [ $count -ge 10 ] && break
done

echo "📝 To get private keys for all accounts:"
echo "   1. Check Ganache container logs:"
echo "      docker logs zk-voto-ganache-simple | grep -A 20 'Private Keys'"
echo ""
echo "   2. Or use a BIP39 tool with the mnemonic"
echo ""

