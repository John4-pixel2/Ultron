#!/bin/bash
# Telegram Bot Network Fix Script
# Run this to diagnose and fix connection issues

echo "=========================================="
echo "🔧 Telegram Bot Network Fix"
echo "=========================================="
echo ""

# Test 1: DNS Resolution
echo "🧪 Test 1: DNS Resolution..."
if nslookup api.telegram.org > /dev/null 2>&1; then
    echo "✅ DNS OK"
else
    echo "❌ DNS FAILED - switching to Google DNS..."
    # Change DNS to Google
    networksetup -setdnsservers "Wi-Fi" 8.8.8.8 8.8.4.4
    echo "🔄 Changed DNS to Google (8.8.8.8)"
fi

# Test 2: Direct Connection
echo ""
echo "🧪 Test 2: Direct HTTPS Connection..."
if curl -s --max-time 5 -o /dev/null -w "%{http_code}" https://api.telegram.org | grep -q "200\|409"; then
    echo "✅ HTTPS Connection OK"
else
    echo "❌ HTTPS BLOCKED"
    echo "Possible causes:"
    echo "  • Corporate firewall"
    echo "  • VPN blocking Telegram"
    echo "  • ISP restriction"
fi

# Test 3: Proxy Detection
echo ""
echo "🧪 Test 3: Checking for proxies..."
PROXY_VARS=$(env | grep -i proxy | wc -l)
if [ $PROXY_VARS -gt 0 ]; then
    echo "⚠️  Proxy detected:"
    env | grep -i proxy
    echo ""
    echo "To disable proxy temporarily:"
    echo "  unset HTTP_PROXY HTTPS_PROXY http_proxy https_proxy"
else
    echo "✅ No proxy detected"
fi

# Test 4: Route to Telegram
echo ""
echo "🧪 Test 4: Network route..."
echo "Tracing route to api.telegram.org..."
traceroute -m 5 api.telegram.org 2>/dev/null | tail -3 || echo "traceroute not available"

echo ""
echo "=========================================="
echo "🔧 QUICK FIXES TO TRY:"
echo "=========================================="
echo ""
echo "Option 1 - Mobile Hotspot (fastest):"
echo "  1. Enable hotspot on your phone"
echo "  2. Connect Mac to hotspot"
echo "  3. Run: python3 bots/telegram_sommelier.py"
echo ""
echo "Option 2 - Change DNS:"
echo "  sudo networksetup -setdnsservers 'Wi-Fi' 8.8.8.8 8.8.4.4"
echo ""
echo "Option 3 - Disable proxy:"
echo "  unset HTTP_PROXY HTTPS_PROXY http_proxy https_proxy"
echo ""
echo "Option 4 - Try different network:"
echo "  Switch from Ethernet to Wi-Fi or vice versa"
echo ""
echo "Option 5 - Use Cloudflare WARP (VPN):"
echo "  brew install cloudflare-warp"
echo "  warp-cli connect"
echo ""
