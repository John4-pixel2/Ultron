#!/bin/bash
# ============================================================
# 🔒 Deploy RLS Automation Edge Function
# Run this script to deploy the secure Edge Function to Supabase
# ============================================================

set -e

echo "🚀 Deploying RLS Automation Edge Function"
echo "============================================================"

# Check if supabase CLI is installed
if ! command -v supabase &> /dev/null; then
    echo "❌ Supabase CLI not found"
    echo "   Install: npm install -g supabase"
    exit 1
fi

# Check if logged in
if ! supabase projects list &> /dev/null; then
    echo "❌ Not logged in to Supabase"
    echo "   Run: supabase login"
    exit 1
fi

# Get project ref
PROJECT_REF="ffzmgcajavqkmhizgqzq"
echo "📦 Project: $PROJECT_REF"

# Link project if not already linked
if [ ! -f "supabase/config.toml" ]; then
    echo "🔗 Linking project..."
    supabase link --project-ref $PROJECT_REF
fi

# Deploy the function
echo "📤 Deploying function 'rls-automation'..."
supabase functions deploy rls-automation --project-ref $PROJECT_REF

# Set secrets
echo "🔐 Setting environment secrets..."
echo "   Note: You'll need to set SUPABASE_SERVICE_ROLE_KEY manually"
echo "   Get it from: https://supabase.com/dashboard/project/$PROJECT_REF/settings/api"

# The service role key should be set via:
# supabase secrets set --project-ref $PROJECT_REF SUPABASE_SERVICE_ROLE_KEY=your_key

echo ""
echo "✅ Deployment Complete!"
echo "============================================================"
echo ""
echo "🔗 Function URL:"
echo "   https://$PROJECT_REF.supabase.co/functions/v1/rls-automation"
echo ""
echo "📝 To set the service role key:"
echo "   supabase secrets set --project-ref $PROJECT_REF SUPABASE_SERVICE_ROLE_KEY=<your_key>"
echo ""
echo "🧪 Test the function:"
echo "   curl -X POST https://$PROJECT_REF.supabase.co/functions/v1/rls-automation \\"
echo "     -H 'Authorization: Bearer <service_role_key>' \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d '{"
echo "       \"operation\": \"enable_rls_on_table\","
echo "       \"params\": {\"table_name\": \"accounts\"},"
echo "       \"reason\": \"Security fix - enable RLS\","
echo "       \"requested_by\": \"security_agent\""
echo "     }'"
echo ""
echo "⚠️  IMPORTANT:"
echo "   1. Set the service role key as a secret (not in code!)"
echo "   2. Test with dry-run first"
echo "   3. Monitor admin_sql_log for all executions"
echo "============================================================"
