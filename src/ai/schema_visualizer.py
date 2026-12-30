#!/usr/bin/env python3
"""
Schema Visualizer für Supabase RAG System
Visualisiert Tabellen, Beziehungen, RLS-Policies und Performance-Hotspots
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional


class SchemaVisualizer:
    """Visualisiert Supabase Schema mit RLS-Overlay und Performance-Analyse"""

    def __init__(self):
        self.project_url = os.getenv("SUPABASE_URL")
        self.anon_key = os.getenv("SUPABASE_ANON_KEY")
        self.service_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

        print("🔍 Schema Visualizer für Supabase RAG")
        print("=" * 50)

        if not self.project_url:
            print("❌ Supabase URL nicht gefunden")
            return

        print(f"✅ Projekt: {self.project_url}")
        print(f"✅ Anon Key: {'✅' if self.anon_key else '❌'}")
        print(f"✅ Service Key: {'✅' if self.service_key else '❌'}")

    def analyze_rag_schema(self) -> Dict[str, Any]:
        """Analysiert das RAG Schema und liefert Metadaten"""

        # RAG Tabellen Metadaten
        tables = {
            "code_embeddings": {
                "description": "Haupttabelle für Code-Chunks mit Vektor-Embeddings",
                "columns": {
                    "id": {
                        "type": "uuid",
                        "pk": True,
                        "description": "Primärschlüssel",
                    },
                    "file_path": {
                        "type": "text",
                        "description": "Vollständiger Dateipfad",
                    },
                    "file_name": {"type": "text", "description": "Dateiname"},
                    "chunk_text": {
                        "type": "text",
                        "description": "Text des Code-Chunks",
                    },
                    "content": {
                        "type": "text",
                        "description": "Vollständiger Code-Inhalt",
                    },
                    "start_line": {"type": "integer", "description": "Startzeile"},
                    "end_line": {"type": "integer", "description": "Endzeile"},
                    "chunk_type": {
                        "type": "text",
                        "description": "Typ: function/class/imports/code_block",
                    },
                    "embedding": {
                        "type": "vector(1536)",
                        "description": "1536-dimensionaler Vektor",
                    },
                    "chunk_hash": {
                        "type": "text",
                        "unique": True,
                        "description": "Einzigartiger Hash",
                    },
                    "metadata": {
                        "type": "jsonb",
                        "description": "Metadaten (tenant_id, etc.)",
                    },
                    "created_at": {
                        "type": "timestamptz",
                        "description": "Erstellzeitpunkt",
                    },
                    "updated_at": {
                        "type": "timestamptz",
                        "description": "Update-Zeitpunkt",
                    },
                },
                "indexes": [
                    "idx_code_embeddings_embedding (IVFFlat vector_l2_ops)",
                    "idx_code_embeddings_chunk_text_trgm (GIN trigram)",
                    "idx_file_path (B-Tree)",
                    "idx_file_name (B-Tree)",
                    "idx_chunk_type (B-Tree)",
                    "idx_chunk_hash (B-Tree)",
                ],
                "rls_policies": [
                    "embeddings_read_authenticated (SELECT für auth users mit tenant filter)",
                    "embeddings_service_role (INSERT/UPDATE nur für service role)",
                ],
                "access_level": "mixed",  # Lesen für auth, Schreiben nur service role
                "sensitivity": "high",  # Enthält Code und potenzielle PII
                "hotspot": True,  # Hohe Schreib/Lese-Frequenz
            },
            "rag_search_history": {
                "description": "Suchhistorie mit User-Tracking und Analytics",
                "columns": {
                    "id": {"type": "uuid", "pk": True},
                    "user_id": {"type": "uuid", "description": "Anonyme User-ID"},
                    "query_text": {"type": "text", "description": "Suchanfrage"},
                    "filters": {"type": "jsonb", "description": "Angewendete Filter"},
                    "results": {"type": "jsonb", "description": "Suchergebnisse"},
                    "clicked_result": {
                        "type": "jsonb",
                        "description": "Geklicktes Ergebnis",
                    },
                    "response_time_ms": {
                        "type": "integer",
                        "description": "Antwortzeit in ms",
                    },
                    "user_feedback": {
                        "type": "integer",
                        "description": "User-Feedback (1/0/-1)",
                    },
                    "search_type": {
                        "type": "text",
                        "description": "Suchtyp (semantic/keyword/hybrid)",
                    },
                    "results_count": {
                        "type": "integer",
                        "description": "Anzahl Ergebnisse",
                    },
                    "created_at": {
                        "type": "timestamptz",
                        "description": "Suchzeitpunkt",
                    },
                },
                "indexes": [
                    "idx_rag_search_history_user (user_id)",
                    "idx_rag_search_history_created (created_at DESC)",
                    "idx_rag_search_history_query (query_text)",
                ],
                "rls_policies": ["search_history_own (Nur eigene Historie sichtbar)"],
                "access_level": "user_scoped",
                "sensitivity": "medium",
                "hotspot": True,
            },
            "code_insights": {
                "description": "KI-generierte Code-Einblicke",
                "columns": {
                    "id": {"type": "uuid", "pk": True},
                    "file_path": {"type": "text", "description": "Dateipfad"},
                    "insight_type": {
                        "type": "text",
                        "description": "Typ: security/performance/architecture",
                    },
                    "insight": {"type": "text", "description": "Einblick-Text"},
                    "confidence_score": {
                        "type": "double precision",
                        "description": "Vertrauensscore 0-1",
                    },
                    "metadata": {
                        "type": "jsonb",
                        "description": "Zusätzliche Metadaten",
                    },
                    "created_at": {
                        "type": "timestamptz",
                        "description": "Erstellzeitpunkt",
                    },
                },
                "indexes": [],
                "rls_policies": [
                    "insights_read_authenticated (Lesen für auth users)",
                    "insights_service_role (Schreiben nur service role)",
                ],
                "access_level": "mixed",
                "sensitivity": "medium",
                "hotspot": False,
            },
            "learning_patterns": {
                "description": "Lernmuster zur Systemverbesserung",
                "columns": {
                    "id": {"type": "uuid", "pk": True},
                    "user_id": {"type": "uuid", "description": "User-ID"},
                    "pattern_type": {"type": "text", "description": "Pattern-Typ"},
                    "pattern_data": {"type": "jsonb", "description": "Pattern-Daten"},
                    "weight": {"type": "double precision", "description": "Gewichtung"},
                    "frequency": {"type": "integer", "description": "Häufigkeit"},
                    "effectiveness_score": {
                        "type": "double precision",
                        "description": "Effektivität",
                    },
                    "last_seen": {
                        "type": "timestamptz",
                        "description": "Zuletzt gesehen",
                    },
                    "created_at": {"type": "timestamptz", "description": "Erstellt"},
                    "updated_at": {"type": "timestamptz", "description": "Update"},
                },
                "indexes": [
                    "idx_learning_patterns_type (pattern_type)",
                    "idx_learning_patterns_effectiveness (effectiveness_score DESC, frequency DESC)",
                ],
                "rls_policies": [
                    "learning_patterns_own (Nur eigene Patterns sichtbar)"
                ],
                "access_level": "user_scoped",
                "sensitivity": "low",
                "hotspot": False,
            },
            "file_processing_queue": {
                "description": "Queue für Hintergrund-Verarbeitung",
                "columns": {
                    "id": {"type": "bigserial", "pk": True},
                    "file_path": {"type": "text", "description": "Dateipfad"},
                    "status": {
                        "type": "text",
                        "description": "Status: pending/processing/completed/failed",
                    },
                    "priority": {"type": "integer", "description": "Priorität"},
                    "attempts": {"type": "integer", "description": "Versuche"},
                    "payload": {"type": "jsonb", "description": "Zusätzliche Daten"},
                    "error_message": {"type": "text", "description": "Fehlermeldung"},
                    "created_at": {"type": "timestamptz", "description": "Erstellt"},
                    "updated_at": {"type": "timestamptz", "description": "Update"},
                    "processed_at": {
                        "type": "timestamptz",
                        "description": "Verarbeitet",
                    },
                },
                "indexes": [
                    "idx_file_queue_status (status)",
                    "idx_file_queue_priority (priority DESC, created_at)",
                ],
                "rls_policies": ["file_queue_service_role (Nur service role)"],
                "access_level": "service_only",
                "sensitivity": "medium",
                "hotspot": True,
            },
            "audit_log": {
                "description": "Audit-Log für Schema-Änderungen",
                "columns": {
                    "id": {"type": "uuid", "pk": True},
                    "actor": {"type": "uuid", "description": "Wer hat geändert"},
                    "action": {"type": "text", "description": "Aktion"},
                    "target_table": {"type": "text", "description": "Ziel-Tabelle"},
                    "payload": {"type": "jsonb", "description": "Details"},
                    "created_at": {"type": "timestamptz", "description": "Zeitpunkt"},
                },
                "indexes": [],
                "rls_policies": [
                    "audit_log_service_role (Schreiben service role, Lesen auth)"
                ],
                "access_level": "mixed",
                "sensitivity": "high",
                "hotspot": False,
            },
        }

        return tables

    def generate_erd_dot(self, tables: Dict[str, Any]) -> str:
        """Generiert DOT-Datei für Graphviz ERD"""

        dot_content = """digraph RAG_ERD {
    // RAG Schema Entity Relationship Diagram
    // Generated with Security & Performance Overlay

    // Graph Settings
    rankdir=TB;
    splines=ortho;
    nodesep=0.8;
    ranksep=1.2;
    fontname="Arial";
    fontsize=12;

    // Table Styles
    node [shape=plaintext, fontname="Courier", fontsize=10];

    // Define Tables
"""

        # Tabellen definieren
        for table_name, table_info in tables.items():
            dot_content += f"    {table_name} [label=<\n"
            dot_content += '        <TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0">\n'
            dot_content += f'            <TR><TD BGCOLOR="#e1f5fe" COLSPAN="2"><FONT COLOR="white"><B>{table_name}</B></FONT></TD></TR>\n'
            dot_content += f'            <TR><TD COLSPAN="2" BGCOLOR="#f3f4f6"><FONT COLOR="#666">{table_info["description"]}</FONT></TD></TR>\n'

            # Spalten
            for col_name, col_info in table_info["columns"].items():
                col_type = col_info["type"]
                pk_marker = "🔑" if col_info.get("pk") else ""
                unique_marker = "🔒" if col_info.get("unique") else ""

                # Farbcodierung nach Sensitivity
                if table_info["sensitivity"] == "high":
                    bg_color = "#ffebee"
                elif table_info["sensitivity"] == "medium":
                    bg_color = "#fff3e0"
                else:
                    bg_color = "#f1f8e9"

                dot_content += f'            <TR><TD BGCOLOR="{bg_color}" ALIGN="LEFT">{pk_marker}{unique_marker} {col_name}</TD><TD BGCOLOR="{bg_color}" ALIGN="LEFT">{col_type}</TD></TR>\n'

            # RLS Status
            rls_status = "✅ RLS" if table_info["rls_policies"] else "❌ Kein RLS"
            access_level = table_info["access_level"]
            hotspot_marker = "🔥" if table_info["hotspot"] else ""

            dot_content += f'            <TR><TD COLSPAN="2" BGCOLOR="#e8f5e8"><FONT COLOR="#333">{rls_status} | {access_level} {hotspot_marker}</FONT></TD></TR>\n'
            dot_content += "        </TABLE>\n"
            dot_content += "    >];\n\n"

        # Beziehungen (vereinfacht für RAG)
        dot_content += """
    // Relationships (simplified for RAG)
    rag_search_history -> code_embeddings [label="searches", style=dashed];
    code_insights -> code_embeddings [label="analyzes", style=dashed];
    learning_patterns -> rag_search_history [label="learns from", style=dashed];
    audit_log -> code_embeddings [label="audits changes", style=dashed, color=red];
    file_processing_queue -> code_embeddings [label="populates", style=dashed, color=blue];

    // Legend
    subgraph cluster_legend {
        label="Legende";
        rankdir=LR;

        key [label=<
            <TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0">
                <TR><TD BGCOLOR="#e1f5fe"><FONT COLOR="white"><B>Legende</B></FONT></TD></TR>
                <TR><TD>🔑 Primärschlüssel</TD></TR>
                <TR><TD>🔒 Unique Constraint</TD></TR>
                <TR><TD>🔥 Performance Hotspot</TD></TR>
                <TR><TD>✅ RLS aktiviert</TD></TR>
                <TR><TD BGCOLOR="#ffebee">🔴 Hochsensitive</TD></TR>
                <TR><TD BGCOLOR="#fff3e0">🟡 Mittelsensitive</TD></TR>
                <TR><TD BGCOLOR="#f1f8e9">🟢 Niedrigsensitive</TD></TR>
            </TABLE>
        >];
    }
}
"""

        return dot_content

    def generate_rls_overlay(self, tables: Dict[str, Any]) -> str:
        """Generiert RLS-Overlay Analyse"""

        overlay = "# RLS Security Overlay Analyse\n"
        overlay += "=" * 50 + "\n\n"

        # Sicherheits-Ebene Analyse
        overlay += "## 🔒 Sicherheits-Ebenen\n\n"

        service_only = [
            name
            for name, info in tables.items()
            if info["access_level"] == "service_only"
        ]
        user_scoped = [
            name
            for name, info in tables.items()
            if info["access_level"] == "user_scoped"
        ]
        mixed_access = [
            name for name, info in tables.items() if info["access_level"] == "mixed"
        ]

        overlay += f"### 🔑 Service-Role Only ({len(service_only)} Tabellen)\n"
        for table in service_only:
            overlay += f"- **{table}**: Nur für Hintergrund-Prozesse\n"

        overlay += f"\n### 👤 User-Scoped ({len(user_scoped)} Tabellen)\n"
        for table in user_scoped:
            overlay += f"- **{table}**: User kann nur eigene Daten sehen\n"

        overlay += f"\n### 🔀 Mixed Access ({len(mixed_access)} Tabellen)\n"
        for table in mixed_access:
            overlay += f"- **{table}**: Lesen für User, Schreiben für Service\n"

        # Sensitivity Analyse
        overlay += "\n\n## 🚨 Sensitivity-Analyse\n\n"

        high_sensitive = [
            name for name, info in tables.items() if info["sensitivity"] == "high"
        ]
        medium_sensitive = [
            name for name, info in tables.items() if info["sensitivity"] == "medium"
        ]
        low_sensitive = [
            name for name, info in tables.items() if info["sensitivity"] == "low"
        ]

        overlay += f"### 🔴 Hochsensitive ({len(high_sensitive)} Tabellen)\n"
        for table in high_sensitive:
            overlay += f"- **{table}**: Enthält Code/PII - strikte RLS erforderlich\n"

        overlay += f"\n### 🟡 Mittelsensitive ({len(medium_sensitive)} Tabellen)\n"
        for table in medium_sensitive:
            overlay += f"- **{table}**: User-Daten - RLS empfohlen\n"

        overlay += f"\n### 🟢 Niedrigsensitive ({len(low_sensitive)} Tabellen)\n"
        for table in low_sensitive:
            overlay += f"- **{table}**: Öffentliche Daten\n"

        # Performance Hotspots
        overlay += "\n\n## 🔥 Performance Hotspots\n\n"

        hotspots = [name for name, info in tables.items() if info["hotspot"]]
        overlay += f"### 🚨 Kritische Tabellen ({len(hotspots)})\n"
        for table in hotspots:
            table_info = tables[table]
            overlay += f"- **{table}**: {table_info['description']}\n"
            overlay += f"  - **Indexes**: {', '.join(table_info['indexes'][:3])}\n"
            overlay += (
                f"  - **RLS Policies**: {len(table_info['rls_policies'])} aktiv\n"
            )

        return overlay

    def generate_performance_recommendations(self, tables: Dict[str, Any]) -> str:
        """Generiert Performance-Optimierungs-Empfehlungen"""

        recommendations = "# Performance Optimierungs-Empfehlungen\n"
        recommendations += "=" * 50 + "\n\n"

        recommendations += "## ⚡ Index-Optimierungen\n\n"

        for table_name, table_info in tables.items():
            if table_info["hotspot"]:
                recommendations += f"### 📊 {table_name}\n"

                # Prüfe auf fehlende kritische Indexe
                critical_indexes = []
                if "user_id" in str(table_info):
                    critical_indexes.append("user_id")
                if "created_at" in str(table_info):
                    critical_indexes.append("created_at")
                if "status" in str(table_info):
                    critical_indexes.append("status")

                if critical_indexes:
                    recommendations += f"- **Kritische Indexe prüfen**: {', '.join(critical_indexes)}\n"

                # Vektor-Index Empfehlungen
                if "vector" in str(table_info):
                    recommendations += "- **Vektor-Index**: IVFFlat mit lists=100 für optimale Performance\n"

                # RLS-Spalten-Indexe
                if table_info["rls_policies"]:
                    recommendations += "- **RLS-Spalten**: Index auf tenant_id/user_id für RLS-Performance\n"

                recommendations += "\n"

        recommendations += "\n## 🔄 Partitionierungs-Empfehlungen\n\n"
        recommendations += "### 📅 Zeit-basierte Partitionierung\n"
        recommendations += (
            "- **rag_search_history**: Nach created_at partitionieren (monatlich)\n"
        )
        recommendations += (
            "- **audit_log**: Nach created_at partitionieren (wöchentlich)\n"
        )

        recommendations += "\n### 📂 Datei-basierte Partitionierung\n"
        recommendations += "- **code_embeddings**: Nach file_path hash partitionieren für große Repos\n"

        return recommendations

    def generate_visualization_files(self, tables: Dict[str, Any]):
        """Generiert alle Visualisierungs-Dateien"""

        # ERD DOT-Datei
        dot_content = self.generate_erd_dot(tables)
        with open("rag_schema_erd.dot", "w") as f:
            f.write(dot_content)
        print("✅ ERD DOT-Datei erstellt: rag_schema_erd.dot")

        # RLS Overlay
        rls_content = self.generate_rls_overlay(tables)
        with open("rag_schema_rls_analysis.md", "w") as f:
            f.write(rls_content)
        print("✅ RLS-Analyse erstellt: rag_schema_rls_analysis.md")

        # Performance Empfehlungen
        perf_content = self.generate_performance_recommendations(tables)
        with open("rag_schema_performance_recommendations.md", "w") as f:
            f.write(perf_content)
        print(
            "✅ Performance-Empfehlungen erstellt: rag_schema_performance_recommendations.md"
        )

        # Zusammenfassungs-Report
        self.generate_summary_report(tables)

    def generate_summary_report(self, tables: Dict[str, Any]):
        """Generiert zusammenfassenden Report"""

        report = "# RAG Schema Visualisierungs-Report\n"
        report += "=" * 50 + "\n\n"
        report += f"Erstellt am: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

        # Statistiken
        report += "## 📊 Schema Statistiken\n\n"
        report += f"- **Anzahl Tabellen**: {len(tables)}\n"
        report += f"- **Tabellen mit RLS**: {len([t for t in tables.values() if t['rls_policies']])}\n"
        report += f"- **Service-Only Tabellen**: {len([t for t in tables.values() if t['access_level'] == 'service_only'])}\n"
        report += f"- **Performance Hotspots**: {len([t for t in tables.values() if t['hotspot']])}\n"
        report += f"- **Hochsensitive Tabellen**: {len([t for t in tables.values() if t['sensitivity'] == 'high'])}\n\n"

        # Sicherheits-Zusammenfassung
        report += "## 🔒 Sicherheits-Zusammenfassung\n\n"
        report += "### RLS-Status\n"
        for table_name, table_info in tables.items():
            rls_status = "✅" if table_info["rls_policies"] else "❌"
            access_level = table_info["access_level"]
            report += f"- {table_name}: {rls_status} ({access_level})\n"

        # Nächste Schritte
        report += "\n\n## 🚀 Empfohl nächste Schritte\n\n"
        report += "1. **DOT zu PNG konvertieren**: `dot -Tpng rag_schema_erd.dot -o rag_schema_erd.png`\n"
        report += "2. **Supabase Studio prüfen**: ERD im Dashboard vergleichen\n"
        report += (
            "3. **Performance-Indexe umsetzen**: Empfehlungen prüfen und umsetzen\n"
        )
        report += "4. **RLS-Policies testen**: Mit verschiedenen User-Rollen testen\n"
        report += "5. **Monitoring einrichten**: Auf Hotspots achten\n"

        with open("rag_schema_visualization_report.md", "w") as f:
            f.write(report)
        print("✅ Zusammenfassungs-Report erstellt: rag_schema_visualization_report.md")

    def run_analysis(self):
        """Führt komplette Analyse durch"""
        if not self.project_url:
            print("❌ Projekt-URL nicht gefunden - bitte .env konfigurieren")
            return

        print("\n🔍 Analysiere RAG Schema...")

        # Schema analysieren
        tables = self.analyze_rag_schema()

        print(f"✅ {len(tables)} Tabellen analysiert")

        # Visualisierungs-Dateien generieren
        print("\n📊 Erstelle Visualisierungs-Dateien...")
        self.generate_visualization_files(tables)

        print("\n🎉 Schema-Visualisierung abgeschlossen!")
        print("\n📁 Generierte Dateien:")
        print("- rag_schema_erd.dot (für Graphviz)")
        print("- rag_schema_rls_analysis.md (RLS-Security-Analyse)")
        print("- rag_schema_performance_recommendations.md (Performance-Optimierungen)")
        print("- rag_schema_visualization_report.md (Zusammenfassung)")

        print("\n🚀 Nächste Schritte:")
        print("1. DOT zu PNG: `dot -Tpng rag_schema_erd.dot -o rag_schema_erd.png`")
        print("2. In Supabase Studio prüfen")
        print("3. Performance-Empfehlungen umsetzen")
        print("4. RLS-Policies testen")


def main():
    """Hauptfunktion für Schema-Visualisierung"""
    visualizer = SchemaVisualizer()
    visualizer.run_analysis()


if __name__ == "__main__":
    main()
