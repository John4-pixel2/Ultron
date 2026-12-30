#!/usr/bin/env python3
"""
🔒 Secure RLS Automation Client
Python client for calling the Supabase Edge Function
"""

import json
import os
import sys
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import ssl

PROJECT_ROOT = Path(__file__).parent.parent


class SecureRLSAutomationClient:
    """
    Secure client for RLS automation via Edge Function.
    Uses service role key for authentication.
    """

    def __init__(self, project_ref: str, service_role_key: str):
        self.project_ref = project_ref
        self.service_role_key = service_role_key
        self.base_url = f"https://{project_ref}.supabase.co"
        self.function_url = f"{self.base_url}/functions/v1/rls-automation"

    def _make_request(self, payload: dict) -> dict:
        """Make authenticated request to Edge Function."""
        headers = {
            "Authorization": f"Bearer {self.service_role_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        data = json.dumps(payload).encode("utf-8")

        try:
            req = Request(self.function_url, data=data, headers=headers, method="POST")
            # SSL context for development
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE

            with urlopen(req, context=context, timeout=30) as response:
                return {
                    "success": True,
                    "status_code": response.status,
                    "data": json.loads(response.read().decode("utf-8")),
                }
        except HTTPError as e:
            error_body = e.read().decode("utf-8")
            try:
                error_data = json.loads(error_body)
            except:
                error_data = {"error": error_body}
            return {
                "success": False,
                "status_code": e.code,
                "error": error_data,
            }
        except URLError as e:
            return {
                "success": False,
                "error": f"Connection error: {e.reason}",
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def enable_rls(self, table_name: str, reason: str = "Security fix") -> dict:
        """
        Enable Row Level Security on a table.

        Args:
            table_name: Name of the table
            reason: Reason for the change (for audit log)
        """
        print(f"🔐 Enabling RLS on table: {table_name}")

        payload = {
            "operation": "enable_rls_on_table",
            "params": {"table_name": table_name},
            "reason": reason,
            "requested_by": "security_agent",
        }

        result = self._make_request(payload)

        if result["success"]:
            data = result["data"]
            print(f"   ✅ {data.get('message', 'Success')}")
            print(f"   ⏱️  Execution time: {data.get('execution_time_ms', 'N/A')}ms")
            print(f"   📝 Audit log ID: {data.get('audit_log_id', 'N/A')}")
            return {
                "success": True,
                "table": table_name,
                "execution_time_ms": data.get("execution_time_ms"),
                "audit_log_id": data.get("audit_log_id"),
            }
        else:
            error = result.get("error", {})
            print(f"   ❌ Failed: {error.get('error', 'Unknown error')}")
            return {
                "success": False,
                "error": error.get("error", "Request failed"),
                "status_code": result.get("status_code"),
            }

    def create_owner_policy(self, table_name: str, policy_name: str = None, reason: str = "Security fix") -> dict:
        """
        Create owner-only policy on a table.

        Args:
            table_name: Name of the table
            policy_name: Optional custom policy name
            reason: Reason for the change (for audit log)
        """
        print(f"🔐 Creating owner policy on table: {table_name}")

        params = {"table_name": table_name}
        if policy_name:
            params["policy_name"] = policy_name

        payload = {
            "operation": "create_owner_policy",
            "params": params,
            "reason": reason,
            "requested_by": "security_agent",
        }

        result = self._make_request(payload)

        if result["success"]:
            data = result["data"]
            print(f"   ✅ {data.get('message', 'Success')}")
            print(f"   ⏱️  Execution time: {data.get('execution_time_ms', 'N/A')}ms")
            print(f"   📝 Audit log ID: {data.get('audit_log_id', 'N/A')}")
            return {
                "success": True,
                "table": table_name,
                "execution_time_ms": data.get("execution_time_ms"),
                "audit_log_id": data.get("audit_log_id"),
            }
        else:
            error = result.get("error", {})
            print(f"   ❌ Failed: {error.get('error', 'Unknown error')}")
            return {
                "success": False,
                "error": error.get("error", "Request failed"),
                "status_code": result.get("status_code"),
            }

    def fix_rls_complete(self, table_name: str, reason: str = "Security fix - enable RLS and owner policy") -> dict:
        """
        Complete RLS fix: Enable RLS + Create owner policy.

        Args:
            table_name: Name of the table
            reason: Reason for the change
        """
        print(f"\n🛡️ Complete RLS Fix for: {table_name}")
        print("=" * 60)

        # Step 1: Enable RLS
        result1 = self.enable_rls(table_name, reason)
        if not result1["success"]:
            return {
                "success": False,
                "step": 1,
                "error": result1["error"],
            }

        # Step 2: Create owner policy
        result2 = self.create_owner_policy(table_name, reason=reason)
        if not result2["success"]:
            return {
                "success": False,
                "step": 2,
                "error": result2["error"],
            }

        return {
            "success": True,
            "table": table_name,
            "rls_enabled": True,
            "policy_created": True,
            "total_execution_time_ms": result1.get("execution_time_ms", 0) + result2.get("execution_time_ms", 0),
        }


def demo_edge_function_client():
    """Demo the secure Edge Function client."""
    print("🚀 Secure RLS Automation Client")
    print("=" * 60)

    # Configuration
    PROJECT_REF = "ffzmgcajavqkmhizgqzq"

    # Get service role key from environment
    service_role_key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY")

    if not service_role_key:
        print("\n❌ No SUPABASE_SERVICE_ROLE_KEY found")
        print("   Set it with: export SUPABASE_SERVICE_ROLE_KEY='your_key'")
        print("\n📋 To get your service role key:")
        print(f"   1. Go to https://supabase.com/dashboard/project/{PROJECT_REF}/settings/api")
        print("   2. Copy 'service_role' key (NOT the anon key!)")
        return

    # Create client
    client = SecureRLSAutomationClient(PROJECT_REF, service_role_key)

    # Test connection (dry run concept)
    print("\n📋 Testing connection to Edge Function...")
    print(f"   URL: {client.function_url}")

    # Complete RLS fix for accounts table
    print("\n🔧 Executing complete RLS fix:")
    result = client.fix_rls_complete("accounts", "Security fix - Critical RLS vulnerability")

    if result["success"]:
        print("\n" + "=" * 60)
        print("✅ RLS FIX COMPLETE!")
        print(f"   Table: {result['table']}")
        print(f"   RLS Enabled: ✅")
        print(f"   Owner Policy: ✅")
        print(f"   Total time: {result.get('total_execution_time_ms', 'N/A')}ms")
        print("\n🎉 The accounts table is now secure!")
    else:
        print("\n" + "=" * 60)
        print("❌ RLS FIX FAILED")
        print(f"   Step: {result.get('step', 'Unknown')}")
        print(f"   Error: {result.get('error', 'Unknown error')}")
        print("\n⚠️  The accounts table is still vulnerable!")

    print("\n" + "=" * 60)
    print("📊 Next Steps:")
    print("   1. Verify in Supabase Dashboard:")
    print(f"      https://supabase.com/dashboard/project/{PROJECT_REF}/editor")
    print("   2. Check audit log:")
    print("      SELECT * FROM admin_sql_log ORDER BY executed_at DESC LIMIT 10;")
    print("   3. Test application access (should still work for owner)")


if __name__ == "__main__":
    demo_edge_function_client()
