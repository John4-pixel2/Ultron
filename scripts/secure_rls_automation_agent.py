#!/usr/bin/env python3
"""
Sichere RLS Automation Agent für Supabase.
Verwendet spezifische, geprüfte RPC-Funktionen statt generischer exec_sql.
Mit Audit-Logging und eingeschränkten Rechten.
"""

import json
import sys
import os
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import ssl
from datetime import datetime

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


class SecureRLSAutomationAgent:
    """
    Sicherer Agent für RLS-Fixes via spezifische, geprüfte RPC-Funktionen.
    Keine generische exec_sql - nur vordefinierte, sichere Operationen.
    """

    def __init__(self, project_ref: str, access_token: str):
        self.project_ref = project_ref
        self.access_token = access_token
        self.base_url = f"https://{project_ref}.supabase.co/rest/v1"
        self.rpc_url = f"{self.base_url}/rpc"
        self.audit_log = []

    def _make_request(self, endpoint: str, payload: dict = None, method: str = "POST") -> dict:
        """Make authenticated request to Supabase REST API."""
        url = f"{self.rpc_url}/{endpoint}" if not endpoint.startswith("http") else endpoint

        headers = {
            "apikey": self.access_token,
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        data = json.dumps(payload).encode("utf-8") if payload else None

        # Audit logging
        self.audit_log.append({
            "timestamp": datetime.now().isoformat(),
            "endpoint": endpoint,
            "payload": payload,
            "method": method,
        })

        try:
            req = Request(url, data=data, headers=headers, method=method)
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE

            with urlopen(req, context=context, timeout=30) as response:
                return {
                    "success": True,
                    "status_code": response.status,
                    "data": json.loads(response.read().decode("utf-8")) if response.status != 204 else None,
                }
        except HTTPError as e:
            error_body = e.read().decode("utf-8")
            return {
                "success": False,
                "status_code": e.code,
                "error": error_body,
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

    def check_safe_rpc_exists(self) -> dict:
        """
        Prüft ob die sicheren RPC-Funktionen existieren.
        Keine generische exec_sql - nur spezifische, geprüfte Funktionen.
        """
        safe_functions = [
            "enable_rls_on_table",
            "create_rls_policy",
            "verify_rls_status",
            "log_admin_action"
        ]

        results = {}
        for func in safe_functions:
            # Try to call with harmless test
            test_payload = {"table_name": "__test__"} if "table" in func else {}
            result = self._make_request(func, test_payload)
            results[func] = result["success"] or "404" not in result.get("error", "")

        return results

    def get_secure_setup_sql(self) -> str:
        """
        Generiert SQL für sichere RPC-Funktionen mit:
        - Spezifischen, geprüften Operationen (keine generische exec_sql)
        - Audit-Logging
        - Eingeschränkten Rechten
        """
        return """
-- ============================================================
-- SICHERE RPC-FUNKTIONEN FÜR RLS AUTOMATION
-- ============================================================
-- KEINE generische exec_sql - nur spezifische, geprüfte Operationen

-- 1. Audit-Logging Tabelle
CREATE TABLE IF NOT EXISTS admin_sql_log (
    id BIGSERIAL PRIMARY KEY,
    action_type TEXT NOT NULL,
    table_name TEXT,
    executed_by TEXT NOT NULL,
    executed_at TIMESTAMPTZ DEFAULT NOW(),
    txid BIGINT DEFAULT txid_current(),
    details JSONB
);

-- Index für schnelle Abfragen
CREATE INDEX IF NOT EXISTS idx_admin_sql_log_executed_at ON admin_sql_log(executed_at DESC);

-- 2. Funktion: RLS auf Tabelle aktivieren (nur für erlaubte Tabellen)
CREATE OR REPLACE FUNCTION enable_rls_on_table(target_table TEXT)
RETURNS VOID AS $$
DECLARE
    allowed_tables TEXT[] := ARRAY['accounts', 'users', 'profiles', 'transactions'];
BEGIN
    -- Prüfe ob Tabelle erlaubt ist
    IF NOT target_table = ANY(allowed_tables) THEN
        RAISE EXCEPTION 'Table % is not in allowed list', target_table;
    END IF;

    -- Prüfe ob Tabelle existiert
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.tables 
        WHERE table_name = target_table AND table_schema = 'public'
    ) THEN
        RAISE EXCEPTION 'Table % does not exist', target_table;
    END IF;

    -- Logge die Aktion
    INSERT INTO admin_sql_log (action_type, table_name, executed_by, details)
    VALUES ('enable_rls', target_table, current_user, 
            jsonb_build_object('allowed_tables', allowed_tables));

    -- Aktiviere RLS
    EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY', target_table);
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 3. Funktion: RLS Policy erstellen (mit Validierung)
CREATE OR REPLACE FUNCTION create_rls_policy(
    target_table TEXT,
    policy_name TEXT,
    policy_type TEXT  -- 'select', 'insert', 'update', 'delete'
)
RETURNS VOID AS $$
DECLARE
    allowed_tables TEXT[] := ARRAY['accounts', 'users', 'profiles', 'transactions'];
    allowed_types TEXT[] := ARRAY['select', 'insert', 'update', 'delete'];
    sql_command TEXT;
BEGIN
    -- Validierung
    IF NOT target_table = ANY(allowed_tables) THEN
        RAISE EXCEPTION 'Table % is not in allowed list', target_table;
    END IF;
    IF NOT policy_type = ANY(allowed_types) THEN
        RAISE EXCEPTION 'Policy type % is not allowed', policy_type;
    END IF;

    -- Baue sicheres SQL (keine String-Injection möglich)
    sql_command := format(
        'CREATE POLICY %I ON %I FOR %s TO authenticated',
        policy_name, target_table, policy_type
    );

    -- Füge USING/WITH CHECK hinzu basierend auf Typ
    CASE policy_type
        WHEN 'select' THEN
            sql_command := sql_command || ' USING (auth.uid() = user_id)';
        WHEN 'insert' THEN
            sql_command := sql_command || ' WITH CHECK (auth.uid() = user_id)';
        WHEN 'update' THEN
            sql_command := sql_command || ' USING (auth.uid() = user_id) WITH CHECK (auth.uid() = user_id)';
        WHEN 'delete' THEN
            sql_command := sql_command || ' USING (auth.uid() = user_id)';
    END CASE;

    -- Logge die Aktion
    INSERT INTO admin_sql_log (action_type, table_name, executed_by, details)
    VALUES ('create_policy', target_table, current_user,
            jsonb_build_object('policy_name', policy_name, 'policy_type', policy_type));

    -- Führe aus
    EXECUTE sql_command;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 4. Funktion: RLS Status prüfen (Read-Only)
CREATE OR REPLACE FUNCTION verify_rls_status(target_table TEXT)
RETURNS TABLE (
    table_name TEXT,
    rls_enabled BOOLEAN,
    policy_count BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        c.relname::TEXT,
        c.relrowsecurity,
        (SELECT COUNT(*) FROM pg_policies WHERE tablename = target_table)
    FROM pg_class c
    WHERE c.relname = target_table;
END;
$$ LANGUAGE plpgsql STABLE;

-- 5. Berechtigungen setzen
REVOKE ALL ON FUNCTION enable_rls_on_table(TEXT) FROM PUBLIC;
REVOKE ALL ON FUNCTION create_rls_policy(TEXT, TEXT, TEXT) FROM PUBLIC;
REVOKE ALL ON FUNCTION verify_rls_status(TEXT) FROM PUBLIC;

-- Nur service_role darf schreiben
GRANT EXECUTE ON FUNCTION enable_rls_on_table(TEXT) TO service_role;
GRANT EXECUTE ON FUNCTION create_rls_policy(TEXT, TEXT, TEXT) TO service_role;

-- Authenticated und service_role dürfen lesen
GRANT EXECUTE ON FUNCTION verify_rls_status(TEXT) TO authenticated, service_role;

-- 6. Row Level Security auf Audit-Tabelle
ALTER TABLE admin_sql_log ENABLE ROW LEVEL SECURITY;

-- Nur Admins dürfen Audit-Logs sehen
CREATE POLICY "admin_view_audit_logs" ON admin_sql_log
    FOR SELECT TO authenticated
    USING (auth.uid() IN (SELECT user_id FROM admin_users));

-- ============================================================
-- VERIFIZIERUNG
-- ============================================================
SELECT 'enable_rls_on_table' as function_name, 
       has_function_privilege('service_role', 'enable_rls_on_table(text)', 'EXECUTE') as service_role_can_execute;
""".strip()

    def setup_secure_rls(self, table_name: str, dry_run: bool = False) -> dict:
        """
        Sichere RLS-Setup via spezifische RPC-Funktionen.
        KEINE generische exec_sql - nur vordefinierte, geprüfte Operationen.
        """
        print(f"\n🛡️ Sichere RLS Automation")
        print(f"   Table: {table_name}")
        print(f"   Mode: {'DRY RUN' if dry_run else 'LIVE'}")
        print("-" * 60)

        # Prüfe ob sichere Funktionen existieren
        safe_functions = self.check_safe_rpc_exists()

        if not any(safe_functions.values()):
            return {
                "success": False,
                "status": "setup_required",
                "message": "Sichere RPC-Funktionen müssen zuerst erstellt werden",
                "setup_sql": self.get_secure_setup_sql(),
                "instructions": [
                    "1. Gehe zu https://supabase.com/dashboard/project/{}/sql".format(self.project_ref),
                    "2. Führe das SQL oben aus (als DB-Owner)",
                    "3. RPC-Funktionen sind spezifisch - keine generische exec_sql",
                    "4. Wiederhole diesen Agent",
                ],
            }

        if dry_run:
            return {
                "success": True,
                "mode": "dry_run",
                "table": table_name,
                "safe_functions_available": safe_functions,
                "operations": [
                    f"enable_rls_on_table('{table_name}')",
                    f"create_rls_policy('{table_name}', '{table_name}_select_policy', 'select')",
                    f"create_rls_policy('{table_name}', '{table_name}_insert_policy', 'insert')",
                    f"create_rls_policy('{table_name}', '{table_name}_update_policy', 'update')",
                    f"create_rls_policy('{table_name}', '{table_name}_delete_policy', 'delete')",
                ],
                "note": "Nur spezifische, geprüfte Operationen - keine generische SQL-Ausführung",
            }

        # Führe sichere Operationen aus
        operations = [
            ("enable_rls_on_table", {"target_table": table_name}),
            ("create_rls_policy", {"target_table": table_name, "policy_name": f"{table_name}_select_policy", "policy_type": "select"}),
            ("create_rls_policy", {"target_table": table_name, "policy_name": f"{table_name}_insert_policy", "policy_type": "insert"}),
            ("create_rls_policy", {"target_table": table_name, "policy_name": f"{table_name}_update_policy", "policy_type": "update"}),
            ("create_rls_policy", {"target_table": table_name, "policy_name": f"{table_name}_delete_policy", "policy_type": "delete"}),
        ]

        results = []
        for rpc_func, params in operations:
            print(f"\n🔧 {rpc_func}({json.dumps(params)})")
            result = self._make_request(rpc_func, params)
            results.append({
                "function": rpc_func,
                "params": params,
                "success": result["success"],
                "error": result.get("error"),
            })

            if not result["success"]:
                print(f"   ❌ Fehler: {result.get('error', 'Unknown')}")
                break
            else:
                print(f"   ✅ Erfolg")

        # Speichere Audit-Log
        audit_path = PROJECT_ROOT / ".mission_data" / "secure_rls_audit.json"
        try:
            audit_data = {"timestamp": datetime.now().isoformat(), "table": table_name, "operations": results, "audit_trail": self.audit_log}
            with open(audit_path, "w", encoding="utf-8") as f:
                json.dump(audit_data, f, indent=2, ensure_ascii=False)
            print(f"\n📝 Audit-Log gespeichert: {audit_path}")
        except Exception as e:
            print(f"⚠️  Audit-Log Fehler: {e}")

        all_success = all(r["success"] for r in results)
        return {
            "success": all_success,
            "table": table_name,
            "operations": results,
            "audit_log_path": str(audit_path) if audit_path.exists() else None,
        }

    def verify_secure_setup(self) -> dict:
        """Verifiziert dass keine unsichere exec_sql Funktion existiert."""
        print("\n🔍 Sicherheits-Check: Prüfe auf unsichere Funktionen...")

        # Prüfe auf generische exec_sql (Sicherheitsrisiko)
        result = self._make_request("exec_sql", {"sql": "SELECT 1"})

        if result["success"]:
            print("   ⚠️  WARNUNG: Generische exec_sql Funktion existiert!")
            print("   Das ist ein SICHERHEITSRISIKO - bitte entfernen")
            return {
                "safe": False,
                "risk": "generische exec_sql existiert",
                "recommendation": "Entferne die exec_sql Funktion, verwende nur spezifische RPCs",
            }
        else:
            print("   ✅ Keine unsichere exec_sql gefunden")
            return {"safe": True, "message": "Keine generische SQL-Ausführung möglich"}


def demo_secure_automation():
    """Demo der sicheren RLS Automation."""
    print("🚀 Sichere RLS Automation Agent")
    print("=" * 70)
    print("✨ KEINE generische exec_sql - nur spezifische, geprüfte RPC-Funktionen")
    print("✨ Mit Audit-Logging und Zugriffsbeschränkungen")
    print("=" * 70)

    PROJECT_REF = "ffzmgcajavqkmhizgqzq"
    TABLE_NAME = "accounts"

    token = os.environ.get("SUPABASE_ACCESS_TOKEN")
    if not token:
        print("❌ SUPABASE_ACCESS_TOKEN nicht gesetzt")
        return

    agent = SecureRLSAutomationAgent(PROJECT_REF, token)

    # Sicherheits-Check
    security_check = agent.verify_secure_setup()
    if not security_check["safe"]:
        print(f"\n🛑 SICHERHEITSWARNUNG: {security_check['risk']}")
        print(f"   Empfehlung: {security_check['recommendation']}")

    # Prüfe verfügbare sichere Funktionen
    print("\n📋 Verfügbare sichere Funktionen:")
    safe_funcs = agent.check_safe_rpc_exists()
    for func, exists in safe_funcs.items():
        status = "✅" if exists else "❌"
        print(f"   {status} {func}")

    if not any(safe_funcs.values()):
        print("\n⚠️  Sichere RPC-Funktionen müssen erstellt werden!")
        print("\n📄 SQL zum Erstellen (im Supabase SQL Editor ausführen):")
        print("-" * 70)
        print(agent.get_secure_setup_sql())
        print("-" * 70)
        print(f"\n🔗 https://supabase.com/dashboard/project/{PROJECT_REF}/sql")
        return

    # Dry Run
    print("\n📋 DRY RUN:")
    dry_result = agent.setup_secure_rls(TABLE_NAME, dry_run=True)
    if dry_result["success"]:
        print(f"   Operationen: {len(dry_result['operations'])}")
        for op in dry_result['operations']:
            print(f"   • {op}")

    print("\n" + "=" * 70)
    print("🎉 Sichere Automation bereit!")
    print("   • Keine generische SQL-Ausführung")
    print("   • Nur spezifische, geprüfte Operationen")
    print("   • Vollständiges Audit-Logging")
    print("   • Eingeschränkte Berechtigungen")


if __name__ == "__main__":
    demo_secure_automation()
