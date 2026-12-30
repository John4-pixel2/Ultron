#!/usr/bin/env python3
"""
Schema Analyse und Empfehlungen für bestehendes Supabase Schema
Analysiert die bereitgestellten Tabellen und gibt konkrete Optimierungen
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional


class SchemaAnalyzer:
    """Analysiert bestehendes Schema und gibt Empfehlungen"""

    def __init__(self):
        print("🔍 Schema Analyse für bestehendes Supabase Projekt")
        print("=" * 60)

        # Schema aus dem User-Request extrahieren
        self.tables = self._parse_schema_from_request()

        print(f"✅ {len(self.tables)} Tabellen analysiert")

    def _parse_schema_from_request(self) -> Dict[str, Any]:
        """Parst das Schema aus dem User-Request"""

        tables = {}

        # accounts Tabelle
        tables["accounts"] = {
            "description": "Benutzerkonten mit Guthaben",
            "columns": {
                "id": {"type": "bigint", "pk": True, "nullable": False},
                "owner": {"type": "text", "nullable": False},
                "customer_number": {"type": "text", "unique": True, "nullable": False},
                "account_type": {"type": "text", "nullable": True},
                "balance": {"type": "real", "nullable": False},
                "address": {"type": "jsonb", "nullable": True},
                "created_at": {"type": "timestamp with time zone", "nullable": False},
            },
            "indexes": ["accounts_pkey"],
            "constraints": ["accounts_pkey"],
            "rls_enabled": False,
            "sensitive": "high",
            "estimated_rows": "100K+",
            "query_patterns": ["customer_number", "owner", "balance"],
            "access_level": "user_data",
        }

        # agent_activities Tabelle
        tables["agent_activities"] = {
            "description": "Agent-Aktivitäts-Log",
            "columns": {
                "id": {"type": "uuid", "pk": True, "nullable": False},
                "agent_type": {"type": "text", "nullable": False},
                "activity": {"type": "text", "nullable": False},
                "metadata": {"type": "jsonb", "nullable": True},
                "session_id": {"type": "text", "nullable": True},
                "created_at": {"type": "timestamp with time zone", "nullable": False},
                "user_id": {"type": "uuid", "nullable": True, "fk": "auth.users(id)"},
            },
            "indexes": ["agent_activities_pkey", "agent_activities_user_id_fkey"],
            "constraints": ["agent_activities_pkey", "agent_activities_user_id_fkey"],
            "rls_enabled": True,
            "sensitive": "medium",
            "estimated_rows": "1M+",
            "query_patterns": ["user_id", "agent_type", "created_at"],
            "access_level": "user_scoped",
        }

        # analytics_events Tabelle
        tables["analytics_events"] = {
            "description": "Analytics-Ereignisse",
            "columns": {
                "id": {"type": "uuid", "pk": True, "nullable": False},
                "event_type": {"type": "text", "nullable": False},
                "metadata": {"type": "jsonb", "nullable": True},
                "session_id": {"type": "text", "nullable": True},
                "created_at": {"type": "timestamp with time zone", "nullable": False},
                "user_id": {"type": "uuid", "nullable": True, "fk": "auth.users(id)"},
            },
            "indexes": ["analytics_events_pkey", "analytics_events_user_id_fkey"],
            "constraints": ["analytics_events_pkey", "analytics_events_user_id_fkey"],
            "rls_enabled": True,
            "sensitive": "medium",
            "estimated_rows": "10M+",
            "query_patterns": ["user_id", "event_type", "created_at"],
            "access_level": "user_scoped",
        }

        # feedback Tabelle
        tables["feedback"] = {
            "description": "User-Feedback und Bewertungen",
            "columns": {
                "id": {"type": "uuid", "pk": True, "nullable": False},
                "rating": {"type": "integer", "nullable": False},
                "feedback": {"type": "text", "nullable": True},
                "page": {"type": "text", "nullable": True},
                "session_id": {"type": "text", "nullable": True},
                "user_agent": {"type": "text", "nullable": True},
                "screen_size": {"type": "text", "nullable": True},
                "created_at": {"type": "timestamp with time zone", "nullable": False},
                "user_id": {"type": "uuid", "nullable": True, "fk": "auth.users(id)"},
            },
            "indexes": ["feedback_pkey", "feedback_user_id_fkey"],
            "constraints": ["feedback_pkey", "feedback_user_id_fkey"],
            "rls_enabled": True,
            "sensitive": "medium",
            "estimated_rows": "100K+",
            "query_patterns": ["user_id", "rating", "created_at"],
            "access_level": "user_scoped",
        }

        # health_check Tabelle
        tables["health_check"] = {
            "description": "System-Health-Check",
            "columns": {
                "id": {"type": "uuid", "pk": True, "nullable": False},
                "created_at": {"type": "timestamp with time zone", "nullable": False},
            },
            "indexes": ["health_check_pkey"],
            "constraints": ["health_check_pkey"],
            "rls_enabled": False,
            "sensitive": "low",
            "estimated_rows": "1K+",
            "query_patterns": ["created_at"],
            "access_level": "public",
        }

        # sessions Tabelle
        tables["sessions"] = {
            "description": "User-Sessions",
            "columns": {
                "id": {"type": "uuid", "pk": True, "nullable": False},
                "user_id": {"type": "uuid", "nullable": True, "fk": "auth.users(id)"},
                "last_activity": {
                    "type": "timestamp with time zone",
                    "nullable": False,
                },
                "user_agent": {"type": "text", "nullable": True},
                "ip_address": {"type": "text", "nullable": True},
                "created_at": {"type": "timestamp with time zone", "nullable": False},
            },
            "indexes": ["sessions_pkey", "sessions_user_id_fkey"],
            "constraints": ["sessions_pkey", "sessions_user_id_fkey"],
            "rls_enabled": True,
            "sensitive": "high",
            "estimated_rows": "100K+",
            "query_patterns": ["user_id", "last_activity", "created_at"],
            "access_level": "user_scoped",
        }

        # supervisor_logs Tabelle
        tables["supervisor_logs"] = {
            "description": "Supervisor-Log",
            "columns": {
                "id": {"type": "uuid", "pk": True, "nullable": False},
                "mission_id": {"type": "text", "nullable": True},
                "timestamp": {"type": "timestamp with time zone", "nullable": False},
                "status": {"type": "text", "nullable": True},
                "message": {"type": "text", "nullable": True},
                "details": {"type": "jsonb", "nullable": True},
            },
            "indexes": ["supervisor_logs_pkey"],
            "constraints": ["supervisor_logs_pkey"],
            "rls_enabled": False,
            "sensitive": "medium",
            "estimated_rows": "10K+",
            "query_patterns": ["mission_id", "status", "timestamp"],
            "access_level": "service_only",
        }

        return tables

    def analyze_missing_tenant_id(self) -> Dict[str, Any]:
        """Analysiert ob tenant_id für Multi-Tenant benötigt wird"""

        analysis = {"has_tenant_id": False, "tenant_columns": [], "recommendations": []}

        # Prüfe auf tenant_id Spalten
        for table_name, table_info in self.tables.items():
            tenant_cols = [
                col
                for col, info in table_info["columns"].items()
                if "tenant" in col.lower()
            ]
            if tenant_cols:
                analysis["has_tenant_id"] = True
                analysis["tenant_columns"].extend(
                    [f"{table_name}.{col}" for col in tenant_cols]
                )

        # Generiere Empfehlungen
        if not analysis["has_tenant_id"]:
            analysis["recommendations"].append(
                {
                    "priority": "HIGH",
                    "type": "tenant_isolation",
                    "description": "Keine tenant_id Spalten für Multi-Tenant-Isolation gefunden",
                    "sql": "ALTER TABLE public.accounts ADD COLUMN tenant_id text;",
                    "tables_affected": [
                        "accounts",
                        "agent_activities",
                        "analytics_events",
                        "feedback",
                        "sessions",
                    ],
                }
            )
        else:
            analysis["recommendations"].append(
                {
                    "priority": "MEDIUM",
                    "type": "tenant_indexing",
                    "description": "tenant_id gefunden - Indexe für RLS-Performance erstellen",
                    "sql": "CREATE INDEX CONCURRENTLY idx_accounts_tenant_id ON public.accounts(tenant_id);",
                }
            )

        return analysis

    def generate_missing_indexes(self) -> Dict[str, Any]:
        """Analysiert fehlende kritische Indexe"""

        missing_indexes = {
            "critical_missing": [],
            "performance_indexes": [],
            "recommendations": [],
        }

        # Kritische Indexe für User-Tabellen
        user_tables = [
            "accounts",
            "agent_activities",
            "analytics_events",
            "feedback",
            "sessions",
        ]

        for table in user_tables:
            if table in self.tables:
                table_info = self.tables[table]

                # Prüfe auf user_id Index
                if "user_id" in str(table_info):
                    has_user_index = any(
                        "user_id" in idx for idx in table_info.get("indexes", [])
                    )
                    if not has_user_index:
                        missing_indexes["critical_missing"].append(
                            {
                                "table": table,
                                "column": "user_id",
                                "type": "RLS Performance",
                                "sql": f"CREATE INDEX CONCURRENTLY idx_{table}_user_id ON public.{table}(user_id);",
                            }
                        )

                # Prüfe auf created_at Index (für Zeitreihen)
                if "created_at" in str(table_info):
                    has_time_index = any(
                        "created_at" in idx for idx in table_info.get("indexes", [])
                    )
                    if not has_time_index:
                        missing_indexes["performance_indexes"].append(
                            {
                                "table": table,
                                "column": "created_at",
                                "type": "Time Series",
                                "sql": f"CREATE INDEX CONCURRENTLY idx_{table}_created_at ON public.{table}(created_at DESC);",
                            }
                        )

        # Generiere Empfehlungen
        if missing_indexes["critical_missing"]:
            missing_indexes["recommendations"].append(
                {
                    "priority": "HIGH",
                    "type": "critical_indexes",
                    "description": "Kritische RLS-Indexe fehlen",
                    "count": len(missing_indexes["critical_missing"]),
                    "sql_statements": [
                        item["sql"] for item in missing_indexes["critical_missing"]
                    ],
                }
            )

        if missing_indexes["performance_indexes"]:
            missing_indexes["recommendations"].append(
                {
                    "priority": "MEDIUM",
                    "type": "performance_indexes",
                    "description": "Performance-Indexe für Zeitreihen fehlen",
                    "count": len(missing_indexes["performance_indexes"]),
                    "sql_statements": [
                        item["sql"] for item in missing_indexes["performance_indexes"]
                    ],
                }
            )

        return missing_indexes

    def generate_partitioning_recommendations(self) -> Dict[str, Any]:
        """Analysiert Partitionierungs-Bedarf"""

        partitioning = {"recommendations": [], "large_tables": []}

        # Große Tabellen identifizieren
        for table_name, table_info in self.tables.items():
            estimated_rows = table_info.get("estimated_rows", "0")

            # Konvertiere Schätzungen zu Zahlen
            if "K+" in estimated_rows:
                estimated_num = 1000000  # 1M+
            elif "M+" in estimated_rows:
                estimated_num = 1000000  # 1M+
            elif "100K+" in estimated_rows:
                estimated_num = 100000  # 100K+
            else:
                estimated_num = 1000  # 1K+

            if estimated_num >= 100000:  # 100K+ Zeilen
                partitioning["large_tables"].append(
                    {
                        "table": table_name,
                        "estimated_rows": estimated_num,
                        "partition_column": (
                            "created_at" if "created_at" in str(table_info) else None
                        ),
                    }
                )

        # Generiere Partitionierungs-Empfehlungen
        for table in partitioning["large_tables"]:
            if table["partition_column"]:
                partitioning["recommendations"].append(
                    {
                        "priority": "MEDIUM",
                        "type": "time_partitioning",
                        "table": table["table"],
                        "column": table["partition_column"],
                        "description": f"Zeit-basierte Partitionierung für {table['table']}",
                        "sql": f"""
-- Monatliche Partitionen für {table['table']}
CREATE TABLE public.{table['table']}_y2024m01 PARTITION OF public.{table['table']}
FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');

-- Beispiel für laufende Partitionen
CREATE TABLE public.{table['table']}_y2024m02 PARTITION OF public.{table['table']}
FOR VALUES FROM ('2024-02-01') TO ('2024-03-01');
                    """.strip(),
                    }
                )

        return partitioning

    def generate_rls_recommendations(self) -> Dict[str, Any]:
        """RLS-Empfehlungen für bestehendes Schema"""

        rls_analysis = {
            "tables_without_rls": [],
            "tables_with_rls": [],
            "recommendations": [],
        }

        for table_name, table_info in self.tables.items():
            if table_info.get("rls_enabled", False):
                rls_analysis["tables_without_rls"].append(
                    {
                        "table": table_name,
                        "sensitive": table_info.get("sensitive", "unknown"),
                        "risk": (
                            "high"
                            if table_info.get("sensitive") == "high"
                            else "medium"
                        ),
                    }
                )
            else:
                rls_analysis["tables_with_rls"].append(table_name)

        # Empfehlungen für Tabellen ohne RLS
        for table in rls_analysis["tables_without_rls"]:
            if table["sensitive"] == "high":
                rls_analysis["recommendations"].append(
                    {
                        "priority": "HIGH",
                        "type": "enable_rls",
                        "table": table["table"],
                        "description": f"RLS für hochsensitive Tabelle {table['table']} aktivieren",
                        "sql": f"""
ALTER TABLE public.{table['table']} ENABLE ROW LEVEL SECURITY;

-- User-Zugriff auf eigene Daten
CREATE POLICY "users_own_{table['table']}" ON public.{table['table']}
    FOR ALL TO authenticated
    USING (user_id = current_setting('request.jwt.claims', 'user_id'));

-- Service-Role für alle Operationen
CREATE POLICY "service_role_{table['table']}" ON public.{table['table']}
    FOR ALL TO authenticated
    WITH CHECK (current_setting('request.jwt.claims', 'role') = 'service_role');
                    """.strip(),
                    }
                )
            elif table["sensitive"] == "medium":
                rls_analysis["recommendations"].append(
                    {
                        "priority": "MEDIUM",
                        "type": "enable_rls",
                        "table": table["table"],
                        "description": f"RLS für mittelsensitive Tabelle {table['table']} aktivieren",
                        "sql": f"ALTER TABLE public.{table['table']} ENABLE ROW LEVEL SECURITY;",
                    }
                )

        return rls_analysis

    def generate_monitoring_recommendations(self) -> Dict[str, Any]:
        """Monitoring-Empfehlungen für Performance-Tracking"""

        monitoring = {
            "recommendations": [],
            "critical_queries": [],
            "dashboard_metrics": [],
        }

        # Kritische Queries identifizieren
        critical_patterns = [
            "user_id lookup",
            "time range queries",
            "high frequency analytics",
        ]

        for pattern in critical_patterns:
            monitoring["critical_queries"].append(
                {
                    "pattern": pattern,
                    "description": f"Performance-Tracking für {pattern}",
                    "sql": f"""
-- Query-Performance-Monitoring für {pattern}
SELECT
    query,
    calls,
    total_exec_time,
    rows,
    100.0 * shared_blks_hit / nullif(shared_blks_hit + shared_blks_read, 0) AS hit_percent
FROM pg_stat_statements
WHERE query LIKE '%{pattern}%'
ORDER BY total_exec_time DESC
LIMIT 10;
                """.strip(),
                }
            )

        # Dashboard-Metriken
        monitoring["dashboard_metrics"].extend(
            [
                {
                    "metric": "connection_pool_usage",
                    "description": "Connection-Pool Auslastung",
                    "sql": "SELECT state, count FROM pg_stat_activity WHERE state = 'active';",
                },
                {
                    "metric": "table_sizes",
                    "description": "Tabellengrößen überwachen",
                    "sql": """
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname::text, tablename::text)) AS size,
    pg_total_relation_size(schemaname::text, tablename::text) AS bytes
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname::text, tablename::text) DESC;
                """.strip(),
                },
                {
                    "metric": "index_usage",
                    "description": "Index-Nutzung analysieren",
                    "sql": """
SELECT
    schemaname,
    tablename,
    indexname,
    idx_tup_read,
    idx_tup_fetch,
    idx_scan
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
ORDER BY idx_scan DESC;
                """.strip(),
                },
            ]
        )

        monitoring["recommendations"].append(
            {
                "priority": "MEDIUM",
                "type": "monitoring_setup",
                "description": "Performance-Monitoring einrichten",
                "sql_statements": [
                    metric["sql"] for metric in monitoring["dashboard_metrics"]
                ],
            }
        )

        return monitoring

    def generate_comprehensive_report(self) -> str:
        """Generiert umfassenden Analyse-Report"""

        # Analysen durchführen
        tenant_analysis = self.analyze_missing_tenant_id()
        index_analysis = self.generate_missing_indexes()
        partitioning_analysis = self.generate_partitioning_recommendations()
        rls_analysis = self.generate_rls_recommendations()
        monitoring_analysis = self.generate_monitoring_recommendations()

        report = f"""# Schema Analyse & Optimierungs-Empfehlungen

==================================================

**Analyse-Datum**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Projekt**: https://ffzmgcajavqkmhizgqzq.supabase.co

## 📊 Zusammenfassung

### Analysierte Tabellen: {len(self.tables)}
- **Mit RLS**: {len([t for t in self.tables.values() if t.get('rls_enabled', False)])}
- **Ohne RLS**: {len([t for t in self.tables.values() if not t.get('rls_enabled', False)])}
- **Hochsensitive**: {len([t for t in self.tables.values() if t.get('sensitive') == 'high'])}
- **Große Tabellen (>100K Zeilen)**: {len([t for t in self.tables.values() if 'K+' in t.get('estimated_rows', '') or 'M+' in t.get('estimated_rows', '')])}

## 🔍 Tenant-Isolation Analyse

### Status: {'✅ Vorhanden' if tenant_analysis['has_tenant_id'] else '❌ Fehlend'}

{f"**Gefundene Tenant-Spalten**: {', '.join(tenant_analysis['tenant_columns']) if tenant_analysis['tenant_columns'] else 'Keine'}"}

### Empfehlungen
"""

        for rec in tenant_analysis["recommendations"]:
            report += f"""
#### {rec['priority'].capitalize()} Priorität: {rec['type']}
- **Problem**: {rec['description']}
- **Betroffene Tabellen**: {', '.join(rec.get('tables_affected', []))}
- **SQL**:
```sql
{rec['sql']}
```

"""

        report += f"""
## ⚡ Index-Optimierungen

### Kritische fehlende Indexe: {len(index_analysis['critical_missing'])}
"""

        for missing in index_analysis["critical_missing"]:
            report += f"""
- **Tabelle**: {missing['table']}
- **Spalte**: {missing['column']}
- **Typ**: {missing['type']}
- **SQL**: `{missing['sql']}`
"""

        report += f"""
### Performance-Indexe: {len(index_analysis['performance_indexes'])}
"""

        for perf in index_analysis["performance_indexes"]:
            report += f"""
- **Tabelle**: {perf['table']}
- **Spalte**: {perf['column']}
- **Typ**: {perf['type']}
- **SQL**: `{perf['sql']}`
"""

        report += f"""
## 📅 Partitionierungs-Empfehlungen

### Große Tabellen: {len(partitioning['large_tables'])}
"""

        for table in partitioning["large_tables"]:
            report += f"""
- **Tabelle**: {table['table']}
- **Geschätzte Zeilen**: {table['estimated_rows']}
- **Partition-Spalte**: {table['partition_column']}
"""

        report += """
### Empfehlungen
"""

        for rec in partitioning["recommendations"]:
            report += f"""
#### {rec['priority'].capitalize()} Priorität: Zeit-Partitionierung
- **Tabelle**: {rec['table']}
- **Spalte**: {rec['column']}
- **SQL**:
```sql
{rec['sql']}
```

"""

        report += f"""
## 🔒 RLS-Sicherheit

### Tabellen ohne RLS: {len(rls_analysis['tables_without_rls'])}
"""

        for table in rls_analysis["tables_without_rls"]:
            report += f"""
- **{table['table']}**: Risiko {table['risk']} ({table['sensitive']})
"""

        report += f"""
### Tabellen mit RLS: {len(rls_analysis['tables_with_rls'])}
- {', '.join(rls_analysis['tables_with_rls'])}

### RLS-Empfehlungen
"""

        for rec in rls_analysis["recommendations"]:
            report += f"""
#### {rec['priority'].capitalize()} Priorität: RLS Aktivierung
- **Tabelle**: {rec['table']}
- **Risiko**: {rec['description']}
- **SQL**:
```sql
{rec['sql']}
```

"""

        report += """
## 📊 Performance-Monitoring

### Kritische Query-Patterns
"""

        for query in monitoring_analysis["critical_queries"]:
            report += f"""
- **{query['pattern']}**: {query['description']}
"""

        report += """
### Dashboard-Metriken
"""

        for metric in monitoring_analysis["dashboard_metrics"]:
            report += f"""
- **{metric['metric']}**: {metric['description']}
"""

        report += f"""
### Monitoring-Empfehlung
{monitoring_analysis['recommendations'][0]['description']}

#### SQL-Statements
"""

        for i, sql in enumerate(
            monitoring_analysis["recommendations"][0]["sql_statements"], 1
        ):
            report += f"{i}. ```sql\n{sql}\n```\n\n"

        report += """

## 🚀 Umsetzungs-Pfad

### Phase 1: Kritische Sicherheit (Sofort)
1. **RLS für hochsensitive Tabellen aktivieren**
2. **Tenant-Isolation implementieren** (falls benötigt)
3. **Kritische Indexe erstellen**

### Phase 2: Performance-Optimierung (1 Woche)
1. **Performance-Indexe umsetzen**
2. **Monitoring einrichten**
3. **Query-Performance analysieren**

### Phase 3: Skalierung (1 Monat)
1. **Partitionierung für große Tabellen**
2. **Connection-Pool optimieren**
3. **Automatische Wartung einrichten**

## 🎯 Nächste Schritte

**Frage**: Möchtest du, dass ich die Empfehlungen als "dry_run" erstelle oder direkt als "apply" SQL-Statements generiere?

**Optionen**:
- **dry_run**: Ich erstelle eine detaillierte Empfehlungsliste ohne SQL-Ausführung
- **apply**: Ich generiere direkt ausführbare SQL-Statements mit CREATE/ALTER Befehlen

**Bitte antworte mit "dry_run" oder "apply" + ob ihr tenant_id verwendet.**
"""

        return report

    def save_report(self, report: str):
        """Speichert den Analyse-Report"""
        filename = "schema_analyse_und_empfehlungen.md"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"✅ Analyse-Report gespeichert: {filename}")

    def interactive_mode(self):
        """Interaktiver Modus für Benutzer-Abfragen"""
        print("\n🔍 Interaktiver Schema-Analyse")
        print("=" * 40)

        while True:
            print("\nVerfügbare Analysen:")
            print("1. Tenant-Isolation prüfen")
            print("2. Fehlende Indexe analysieren")
            print("3. Partitionierungs-Bedarf prüfen")
            print("4. RLS-Sicherheit analysieren")
            print("5. Performance-Monitoring planen")
            print("6. Vollständigen Report generieren")
            print("7. Beenden")

            choice = input("\nWähle eine Option (1-7): ").strip()

            if choice == "1":
                analysis = self.analyze_missing_tenant_id()
                print(f"\nTenant-Analyse: {analysis['has_tenant_id']}")
                if analysis["recommendations"]:
                    for rec in analysis["recommendations"]:
                        print(f"- {rec['priority']}: {rec['description']}")

            elif choice == "2":
                analysis = self.generate_missing_indexes()
                print(
                    f"\nFehlende Indexe: {len(analysis['critical_missing'])} kritisch, {len(analysis['performance_indexes'])} performance"
                )

            elif choice == "3":
                analysis = self.generate_partitioning_recommendations()
                print(
                    f"\nPartitionierungs-Bedarf: {len(analysis['large_tables'])} große Tabellen"
                )

            elif choice == "4":
                analysis = self.generate_rls_recommendations()
                print(
                    f"\nRLS-Analyse: {len(analysis['tables_without_rls'])} Tabellen ohne RLS"
                )

            elif choice == "5":
                analysis = self.generate_monitoring_recommendations()
                print(
                    f"\nMonitoring-Empfehlungen: {len(analysis['recommendations'])} Vorschläge"
                )

            elif choice == "6":
                report = self.generate_comprehensive_report()
                self.save_report(report)
                print("\n✅ Vollständiger Report generiert!")

            elif choice == "7":
                print("\n👋 Analyse beendet.")
                break

            else:
                print("\n❌ Ungültige Option. Bitte 1-7 wählen.")


def main():
    """Hauptfunktion"""
    print("🚀 Schema Analyse & Optimierungs-Empfehlungen")
    print("=" * 50)

    analyzer = SchemaAnalyzer()

    # Wähle Modus
    print("\n📋 Modus-Auswahl:")
    print("1. Interaktive Analyse")
    print("2. Vollständiger Report generieren")

    mode = input("\nWähle Modus (1-2): ").strip()

    if mode == "1":
        analyzer.interactive_mode()
    elif mode == "2":
        print("\n📊 Generiere vollständigen Analyse-Report...")
        report = analyzer.generate_comprehensive_report()
        analyzer.save_report(report)
        print("\n🎉 Analyse abgeschlossen! Report gespeichert.")
    else:
        print("\n❌ Ungültige Option. Bitte 1 oder 2 wählen.")


if __name__ == "__main__":
    main()
