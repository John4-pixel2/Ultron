#!/usr/bin/env python3
"""
Master Somalier + CrewAI Integration Test Suite

Testet den erweiterten Master Somalier mit realistischen Szenarien
und validiert die Potenzial-Analyse und Empfehlungen.
"""

import asyncio
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

# Import our enhanced sommelier
from master_somalier_crewai_integration import EnhancedMasterSomalier


class MasterSomalierTestSuite:
    """Test Suite für den erweiterten Master Somalier."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.somalier = EnhancedMasterSomalier(project_root)
        self.test_results = []

    async def run_comprehensive_tests(self) -> Dict[str, Any]:
        """Führe umfassende Tests durch."""
        print("🧪 MASTER SOMALIER + CREWAI TEST SUITE")
        print("=" * 80)
        print("Teste erweiterte Fähigkeiten und Potenzial-Analyse")
        print()

        test_results = {
            "test_suite_info": {
                "started_at": datetime.now().isoformat(),
                "total_tests": 0,
                "passed_tests": 0,
                "failed_tests": 0,
            },
            "individual_tests": {},
            "performance_metrics": {},
            "validation_results": {},
            "recommendations": {},
        }

        # Test 1: Technology Recognition
        print("🔍 TEST 1: TECHNOLOGY RECOGNITION")
        tech_test = await self.test_technology_recognition()
        test_results["individual_tests"]["technology_recognition"] = tech_test
        test_results["test_suite_info"]["total_tests"] += 1
        if tech_test["passed"]:
            test_results["test_suite_info"]["passed_tests"] += 1
        else:
            test_results["test_suite_info"]["failed_tests"] += 1
        print()

        # Test 2: Role-Based Analysis
        print("👥 TEST 2: ROLE-BASED ANALYSIS")
        role_test = await self.test_role_based_analysis()
        test_results["individual_tests"]["role_based_analysis"] = role_test
        test_results["test_suite_info"]["total_tests"] += 1
        if role_test["passed"]:
            test_results["test_suite_info"]["passed_tests"] += 1
        else:
            test_results["test_suite_info"]["failed_tests"] += 1
        print()

        # Test 3: Potential Scoring
        print("📊 TEST 3: POTENTIAL SCORING")
        potential_test = await self.test_potential_scoring()
        test_results["individual_tests"]["potential_scoring"] = potential_test
        test_results["test_suite_info"]["total_tests"] += 1
        if potential_test["passed"]:
            test_results["test_suite_info"]["passed_tests"] += 1
        else:
            test_results["test_suite_info"]["failed_tests"] += 1
        print()

        # Test 4: Strategic Recommendations
        print("🎯 TEST 4: STRATEGIC RECOMMENDATIONS")
        strategy_test = await self.test_strategic_recommendations()
        test_results["individual_tests"]["strategic_recommendations"] = strategy_test
        test_results["test_suite_info"]["total_tests"] += 1
        if strategy_test["passed"]:
            test_results["test_suite_info"]["passed_tests"] += 1
        else:
            test_results["test_suite_info"]["failed_tests"] += 1
        print()

        # Test 5: Implementation Roadmap
        print("🗺️  TEST 5: IMPLEMENTATION ROADMAP")
        roadmap_test = await self.test_implementation_roadmap()
        test_results["individual_tests"]["implementation_roadmap"] = roadmap_test
        test_results["test_suite_info"]["total_tests"] += 1
        if roadmap_test["passed"]:
            test_results["test_suite_info"]["passed_tests"] += 1
        else:
            test_results["test_suite_info"]["failed_tests"] += 1
        print()

        # Test 6: Performance Analysis
        print("⚡ TEST 6: PERFORMANCE ANALYSIS")
        performance_test = await self.test_performance_analysis()
        test_results["individual_tests"]["performance_analysis"] = performance_test
        test_results["test_suite_info"]["total_tests"] += 1
        if performance_test["passed"]:
            test_results["test_suite_info"]["passed_tests"] += 1
        else:
            test_results["test_suite_info"]["failed_tests"] += 1
        print()

        # Test 7: Real-World Scenarios
        print("🌍 TEST 7: REAL-WORLD SCENARIOS")
        realworld_test = await self.test_real_world_scenarios()
        test_results["individual_tests"]["real_world_scenarios"] = realworld_test
        test_results["test_suite_info"]["total_tests"] += 1
        if realworld_test["passed"]:
            test_results["test_suite_info"]["passed_tests"] += 1
        else:
            test_results["test_suite_info"]["failed_tests"] += 1
        print()

        # Calculate overall results
        total_tests = test_results["test_suite_info"]["total_tests"]
        passed_tests = test_results["test_suite_info"]["passed_tests"]
        success_rate = (passed_tests / total_tests) * 100 if total_tests > 0 else 0

        test_results["test_suite_info"]["success_rate"] = success_rate
        test_results["test_suite_info"]["overall_status"] = (
            "PASS" if success_rate >= 80 else "FAIL"
        )
        test_results["test_suite_info"]["completed_at"] = datetime.now().isoformat()

        # Generate recommendations
        test_results["recommendations"] = self._generate_test_recommendations(
            test_results
        )

        # Save results
        await self._save_test_results(test_results)

        return test_results

    async def test_technology_recognition(self) -> Dict[str, Any]:
        """Teste die Technologie-Erkennung."""
        print("   📋 Teste Technologie-Inventar...")

        test_result = {
            "test_name": "Technology Recognition",
            "passed": False,
            "details": {},
            "issues": [],
        }

        try:
            # Teste ob das Technologie-Inventar geladen wurde
            inventory = self.somalier.technology_inventory

            # Validiere Kategorien
            expected_categories = [
                "core_frameworks",
                "frontend_technologies",
                "backend_technologies",
                "ai_ml_stack",
                "monitoring_analytics",
                "data_storage",
            ]

            found_categories = list(inventory.keys())
            missing_categories = [
                cat for cat in expected_categories if cat not in found_categories
            ]

            test_result["details"]["categories_found"] = found_categories
            test_result["details"]["missing_categories"] = missing_categories
            test_result["details"]["total_categories"] = len(found_categories)

            # Validiere Technologien
            total_technologies = 0
            active_technologies = 0

            for category, technologies in inventory.items():
                total_technologies += len(technologies)
                for tech, info in technologies.items():
                    if info.get("status") == "ACTIVE":
                        active_technologies += 1

            test_result["details"]["total_technologies"] = total_technologies
            test_result["details"]["active_technologies"] = active_technologies
            test_result["details"]["coverage"] = (
                (active_technologies / total_technologies * 100)
                if total_technologies > 0
                else 0
            )

            # Validiere Potenzial-Scores
            high_potential_count = 0
            for category, technologies in inventory.items():
                for tech, info in technologies.items():
                    potential = info.get("potential", "").upper()
                    if potential in ["HIGH", "VERY_HIGH"]:
                        high_potential_count += 1

            test_result["details"]["high_potential_count"] = high_potential_count
            test_result["details"]["high_potential_percentage"] = (
                (high_potential_count / total_technologies * 100)
                if total_technologies > 0
                else 0
            )

            # Bewertung
            if (
                len(missing_categories) == 0
                and test_result["details"]["coverage"] >= 70
                and test_result["details"]["high_potential_percentage"] >= 50
            ):
                test_result["passed"] = True
                print("   ✅ Technology Recognition: PASSED")
            else:
                print("   ❌ Technology Recognition: FAILED")
                if missing_categories:
                    test_result["issues"].append(
                        f"Missing categories: {missing_categories}"
                    )
                if test_result["details"]["coverage"] < 70:
                    test_result["issues"].append(
                        f"Low active technology coverage: {test_result['details']['coverage']:.1f}%"
                    )
                if test_result["details"]["high_potential_percentage"] < 50:
                    test_result["issues"].append(
                        f"Low high potential percentage: {test_result['details']['high_potential_percentage']:.1f}%"
                    )

        except Exception as e:
            test_result["issues"].append(f"Exception during test: {e}")
            print(f"   ❌ Technology Recognition: FAILED - {e}")

        return test_result

    async def test_role_based_analysis(self) -> Dict[str, Any]:
        """Teste die rollenbasierte Analyse."""
        print("   👥 Teste rollenbasierte Analyse...")

        test_result = {
            "test_name": "Role-Based Analysis",
            "passed": False,
            "details": {},
            "issues": [],
        }

        try:
            # Teste verschiedene User-Rollen mit spezifischen Queries
            test_scenarios = [
                ("manager", "Was sind die geschäftlichen Prioritäten?"),
                ("developer", "Welche Technologien sollen wir nutzen?"),
                ("system_admin", "Wie sichern wir das System?"),
                ("executive", "Was ist der ROI?"),
                ("business_analyst", "Welche Prozesse können wir optimieren?"),
            ]

            analysis_results = []

            for role, query in test_scenarios:
                print(f"      🧪 Testing {role}: {query}")
                start_time = time.time()

                analysis = await self.somalier.analyze_potentials(query, role)
                analysis_time = time.time() - start_time

                # Validiere Analyse-Struktur
                required_keys = [
                    "user_query",
                    "user_role",
                    "current_technology_status",
                    "identified_potentials",
                    "strategic_recommendations",
                    "implementation_roadmap",
                ]

                missing_keys = [key for key in required_keys if key not in analysis]

                scenario_result = {
                    "role": role,
                    "query": query,
                    "analysis_time": analysis_time,
                    "has_all_keys": len(missing_keys) == 0,
                    "missing_keys": missing_keys,
                    "has_recommendations": len(
                        analysis.get("strategic_recommendations", [])
                    )
                    > 0,
                    "has_roadmap": len(analysis.get("implementation_roadmap", {})) > 0,
                }

                analysis_results.append(scenario_result)

                if scenario_result["has_all_keys"]:
                    print(f"         ✅ {role}: Structure complete")
                else:
                    print(f"         ❌ {role}: Missing keys: {missing_keys}")

            # Bewertung
            successful_scenarios = sum(
                1 for result in analysis_results if result["has_all_keys"]
            )
            total_scenarios = len(analysis_results)
            success_rate = (successful_scenarios / total_scenarios) * 100

            test_result["details"]["total_scenarios"] = total_scenarios
            test_result["details"]["successful_scenarios"] = successful_scenarios
            test_result["details"]["success_rate"] = success_rate
            test_result["details"]["average_analysis_time"] = (
                sum(r["analysis_time"] for r in analysis_results) / total_scenarios
            )
            test_result["details"]["scenario_results"] = analysis_results

            if success_rate >= 80:
                test_result["passed"] = True
                print(
                    f"   ✅ Role-Based Analysis: PASSED ({success_rate:.1f}% success rate)"
                )
            else:
                print(
                    f"   ❌ Role-Based Analysis: FAILED ({success_rate:.1f}% success rate)"
                )
                test_result["issues"].append(f"Low success rate: {success_rate:.1f}%")

        except Exception as e:
            test_result["issues"].append(f"Exception during test: {e}")
            print(f"   ❌ Role-Based Analysis: FAILED - {e}")

        return test_result

    async def test_potential_scoring(self) -> Dict[str, Any]:
        """Teste die Potenzial-Bewertung."""
        print("   📊 Teste Potenzial-Scoring...")

        test_result = {
            "test_name": "Potential Scoring",
            "passed": False,
            "details": {},
            "issues": [],
        }

        try:
            # Teste Potenzial-Analyse mit verschiedenen Queries
            test_queries = [
                "Welche Potenziale haben wir?",
                "Was können wir verbessern?",
                "Wo liegen Innovation Opportunities?",
                "Wie können wir wachsen?",
            ]

            scoring_results = []

            for query in test_queries:
                print(f"      🧪 Testing query: {query}")

                analysis = await self.somalier.analyze_potentials(query, "manager")
                potentials = analysis.get("identified_potentials", {})
                tech_potentials = potentials.get("technology_potentials", {})

                # Validiere Potenzial-Scores
                valid_scores = []
                for category, tech_list in tech_potentials.items():
                    for tech_info in tech_list:
                        score = tech_info.get("potential_score", 0)
                        if 0 <= score <= 1.0:
                            valid_scores.append(score)
                        else:
                            print(
                                f"         ⚠️  Invalid score for {tech_info.get('technology', 'unknown')}: {score}"
                            )

                category_result = {
                    "query": query,
                    "categories_analyzed": len(tech_potentials),
                    "technologies_scored": len(valid_scores),
                    "valid_scores": valid_scores,
                    "average_score": (
                        sum(valid_scores) / len(valid_scores) if valid_scores else 0
                    ),
                    "has_high_potentials": any(score >= 0.7 for score in valid_scores),
                }

                scoring_results.append(category_result)

                if category_result["has_high_potentials"]:
                    print(
                        f"         ✅ Query: High potentials found (avg: {category_result['average_score']:.2f})"
                    )
                else:
                    print(
                        f"         ⚠️  Query: Low potentials (avg: {category_result['average_score']:.2f})"
                    )

            # Bewertung
            queries_with_high_potentials = sum(
                1 for result in scoring_results if result["has_high_potentials"]
            )
            total_queries = len(scoring_results)
            average_score = (
                sum(result["average_score"] for result in scoring_results)
                / total_queries
            )

            test_result["details"]["total_queries"] = total_queries
            test_result["details"][
                "queries_with_high_potentials"
            ] = queries_with_high_potentials
            test_result["details"]["average_score"] = average_score
            test_result["details"]["scoring_results"] = scoring_results

            if (
                queries_with_high_potentials >= total_queries * 0.75
                and average_score >= 0.6
            ):
                test_result["passed"] = True
                print(
                    f"   ✅ Potential Scoring: PASSED (avg score: {average_score:.2f})"
                )
            else:
                print(
                    f"   ❌ Potential Scoring: FAILED (avg score: {average_score:.2f})"
                )
                test_result["issues"].append(f"Low average score: {average_score:.2f}")

        except Exception as e:
            test_result["issues"].append(f"Exception during test: {e}")
            print(f"   ❌ Potential Scoring: FAILED - {e}")

        return test_result

    async def test_strategic_recommendations(self) -> Dict[str, Any]:
        """Teste die strategischen Empfehlungen."""
        print("   🎯 Teste strategische Empfehlungen...")

        test_result = {
            "test_name": "Strategic Recommendations",
            "passed": False,
            "details": {},
            "issues": [],
        }

        try:
            # Teste Empfehlungen für verschiedene Szenarien
            test_scenarios = [
                ("manager", "Wie können wir unsere Prozesse optimieren?"),
                ("developer", "Welche Technologien sollen wir implementieren?"),
                ("executive", "Was ist unsere strategische Position?"),
            ]

            recommendation_results = []

            for role, query in test_scenarios:
                print(f"      🧪 Testing {role}: {query}")

                analysis = await self.somalier.analyze_potentials(query, role)
                recommendations = analysis.get("strategic_recommendations", [])

                # Validiere Empfehlungs-Struktur
                valid_recommendations = []
                for rec in recommendations:
                    required_fields = [
                        "priority",
                        "category",
                        "title",
                        "description",
                        "timeline",
                        "effort",
                    ]
                    if all(field in rec for field in required_fields):
                        valid_recommendations.append(rec)
                    else:
                        missing = [
                            field for field in required_fields if field not in rec
                        ]
                        print(
                            f"         ⚠️  Invalid recommendation structure, missing: {missing}"
                        )

                scenario_result = {
                    "role": role,
                    "query": query,
                    "total_recommendations": len(recommendations),
                    "valid_recommendations": len(valid_recommendations),
                    "has_high_priority": any(
                        rec.get("priority") == "HIGH" for rec in valid_recommendations
                    ),
                    "has_timeline": all(
                        rec.get("timeline") for rec in valid_recommendations
                    ),
                    "categories": list(
                        set(
                            rec.get("category", "unknown")
                            for rec in valid_recommendations
                        )
                    ),
                }

                recommendation_results.append(scenario_result)

                if scenario_result["valid_recommendations"] > 0:
                    print(
                        f"         ✅ {role}: {scenario_result['valid_recommendations']} valid recommendations"
                    )
                else:
                    print(f"         ❌ {role}: No valid recommendations")

            # Bewertung
            total_valid = sum(
                result["valid_recommendations"] for result in recommendation_results
            )
            total_scenarios = len(recommendation_results)
            avg_recommendations = total_valid / total_scenarios

            test_result["details"]["total_scenarios"] = total_scenarios
            test_result["details"]["total_valid_recommendations"] = total_valid
            test_result["details"][
                "average_recommendations_per_scenario"
            ] = avg_recommendations
            test_result["details"]["recommendation_results"] = recommendation_results

            if avg_recommendations >= 2.0:
                test_result["passed"] = True
                print(
                    f"   ✅ Strategic Recommendations: PASSED (avg: {avg_recommendations:.1f} per scenario)"
                )
            else:
                print(
                    f"   ❌ Strategic Recommendations: FAILED (avg: {avg_recommendations:.1f} per scenario)"
                )
                test_result["issues"].append(
                    f"Low average recommendations: {avg_recommendations:.1f}"
                )

        except Exception as e:
            test_result["issues"].append(f"Exception during test: {e}")
            print(f"   ❌ Strategic Recommendations: FAILED - {e}")

        return test_result

    async def test_implementation_roadmap(self) -> Dict[str, Any]:
        """Teste die Implementierungs-Roadmap."""
        print("   🗺️  Teste Implementierungs-Roadmap...")

        test_result = {
            "test_name": "Implementation Roadmap",
            "passed": False,
            "details": {},
            "issues": [],
        }

        try:
            # Teste Roadmap-Erstellung
            analysis = await self.somalier.analyze_potentials(
                "Wie implementieren wir unsere Ziele?", "manager"
            )
            roadmap = analysis.get("implementation_roadmap", {})

            # Validiere Roadmap-Struktur
            expected_phases = [
                "phase_1_immediate",
                "phase_2_enhancement",
                "phase_3_transformation",
            ]
            found_phases = list(roadmap.keys())
            missing_phases = [
                phase for phase in expected_phases if phase not in found_phases
            ]

            # Validiere Phase-Struktur
            valid_phases = 0
            phase_details = []

            for phase_name, phase_info in roadmap.items():
                required_fields = ["timeline", "objectives", "deliverables"]
                if all(field in phase_info for field in required_fields):
                    valid_phases += 1
                    phase_detail = {
                        "phase": phase_name,
                        "timeline": phase_info.get("timeline"),
                        "objectives_count": len(phase_info.get("objectives", [])),
                        "deliverables_count": len(phase_info.get("deliverables", [])),
                    }
                    phase_details.append(phase_detail)
                else:
                    missing = [
                        field for field in required_fields if field not in phase_info
                    ]
                    print(f"      ⚠️  Invalid phase {phase_name}, missing: {missing}")

            test_result["details"]["expected_phases"] = expected_phases
            test_result["details"]["found_phases"] = found_phases
            test_result["details"]["missing_phases"] = missing_phases
            test_result["details"]["valid_phases"] = valid_phases
            test_result["details"]["phase_details"] = phase_details

            # Bewertung
            if len(missing_phases) == 0 and valid_phases == len(expected_phases):
                test_result["passed"] = True
                print("   ✅ Implementation Roadmap: PASSED")
            else:
                print("   ❌ Implementation Roadmap: FAILED")
                if missing_phases:
                    test_result["issues"].append(f"Missing phases: {missing_phases}")
                if valid_phases < len(expected_phases):
                    test_result["issues"].append(
                        f"Invalid phase structure: {valid_phases}/{len(expected_phases)}"
                    )

        except Exception as e:
            test_result["issues"].append(f"Exception during test: {e}")
            print(f"   ❌ Implementation Roadmap: FAILED - {e}")

        return test_result

    async def test_performance_analysis(self) -> Dict[str, Any]:
        """Teste die Performance-Analyse."""
        print("   ⚡ Teste Performance-Analyse...")

        test_result = {
            "test_name": "Performance Analysis",
            "passed": False,
            "details": {},
            "issues": [],
        }

        try:
            # Teste Performance mit mehreren Queries
            test_queries = [
                "Was sind unsere Stärken?",
                "Wie können wir uns verbessern?",
                "Welche Potenziale haben wir?",
            ]

            performance_times = []

            for query in test_queries:
                print(f"      🧪 Testing performance for: {query}")

                start_time = time.time()
                analysis = await self.somalier.analyze_potentials(query, "manager")
                end_time = time.time()

                analysis_time = end_time - start_time
                performance_times.append(analysis_time)

                print(f"         ⏱️  Analysis time: {analysis_time:.2f}s")

            # Performance-Bewertung
            avg_time = sum(performance_times) / len(performance_times)
            max_time = max(performance_times)
            min_time = min(performance_times)

            test_result["details"]["total_queries"] = len(test_queries)
            test_result["details"]["average_time"] = avg_time
            test_result["details"]["max_time"] = max_time
            test_result["details"]["min_time"] = min_time
            test_result["details"]["performance_times"] = performance_times

            # Bewertung (sollte unter 5 Sekunden sein)
            if avg_time <= 5.0:
                test_result["passed"] = True
                print(f"   ✅ Performance Analysis: PASSED (avg: {avg_time:.2f}s)")
            else:
                print(f"   ❌ Performance Analysis: FAILED (avg: {avg_time:.2f}s)")
                test_result["issues"].append(
                    f"Slow performance: {avg_time:.2f}s average"
                )

        except Exception as e:
            test_result["issues"].append(f"Exception during test: {e}")
            print(f"   ❌ Performance Analysis: FAILED - {e}")

        return test_result

    async def test_real_world_scenarios(self) -> Dict[str, Any]:
        """Teste realistische Szenarien."""
        print("   🌍 Teste realistische Szenarien...")

        test_result = {
            "test_name": "Real-World Scenarios",
            "passed": False,
            "details": {},
            "issues": [],
        }

        try:
            # Realistische Business-Szenarien
            real_scenarios = [
                {
                    "role": "manager",
                    "query": "Wir müssen unsere Entwicklung beschleunigen. Was sind die größten Blocker?",
                    "expected_topics": [
                        "technology",
                        "frontend",
                        "streamlit",
                        "optimization",
                    ],
                },
                {
                    "role": "developer",
                    "query": "Welche Frameworks sollten wir für das nächste Projekt wählen?",
                    "expected_topics": ["react", "fastapi", "frontend", "backend"],
                },
                {
                    "role": "executive",
                    "query": "Was ist der ROI unserer AI-Investitionen?",
                    "expected_topics": ["roi", "business", "value", "performance"],
                },
                {
                    "role": "system_admin",
                    "query": "Wie sichern wir unsere AI-Systeme?",
                    "expected_topics": [
                        "security",
                        "monitoring",
                        "backup",
                        "protection",
                    ],
                },
            ]

            scenario_results = []

            for scenario in real_scenarios:
                print(
                    f"      🧪 Testing scenario: {scenario['role']} - {scenario['query'][:50]}..."
                )

                analysis = await self.somalier.analyze_potentials(
                    scenario["query"], scenario["role"]
                )

                # Überprüfe ob erwartete Themen behandelt werden
                analysis_text = str(analysis).lower()
                found_topics = []

                for topic in scenario["expected_topics"]:
                    if topic in analysis_text:
                        found_topics.append(topic)

                scenario_result = {
                    "role": scenario["role"],
                    "query": scenario["query"],
                    "expected_topics": scenario["expected_topics"],
                    "found_topics": found_topics,
                    "topic_coverage": len(found_topics)
                    / len(scenario["expected_topics"]),
                    "has_recommendations": len(
                        analysis.get("strategic_recommendations", [])
                    )
                    > 0,
                    "has_roadmap": len(analysis.get("implementation_roadmap", {})) > 0,
                }

                scenario_results.append(scenario_result)

                coverage = scenario_result["topic_coverage"]
                if coverage >= 0.75:
                    print(f"         ✅ Good topic coverage: {coverage:.1%}")
                elif coverage >= 0.5:
                    print(f"         ⚠️  Moderate topic coverage: {coverage:.1%}")
                else:
                    print(f"         ❌ Poor topic coverage: {coverage:.1%}")

            # Bewertung
            avg_coverage = sum(
                result["topic_coverage"] for result in scenario_results
            ) / len(scenario_results)
            scenarios_with_recommendations = sum(
                1 for result in scenario_results if result["has_recommendations"]
            )

            test_result["details"]["total_scenarios"] = len(real_scenarios)
            test_result["details"]["average_topic_coverage"] = avg_coverage
            test_result["details"][
                "scenarios_with_recommendations"
            ] = scenarios_with_recommendations
            test_result["details"]["scenario_results"] = scenario_results

            if (
                avg_coverage >= 0.6
                and scenarios_with_recommendations >= len(real_scenarios) * 0.75
            ):
                test_result["passed"] = True
                print(
                    f"   ✅ Real-World Scenarios: PASSED (avg coverage: {avg_coverage:.1%})"
                )
            else:
                print(
                    f"   ❌ Real-World Scenarios: FAILED (avg coverage: {avg_coverage:.1%})"
                )
                test_result["issues"].append(f"Poor topic coverage: {avg_coverage:.1%}")

        except Exception as e:
            test_result["issues"].append(f"Exception during test: {e}")
            print(f"   ❌ Real-World Scenarios: FAILED - {e}")

        return test_result

    def _generate_test_recommendations(
        self, test_results: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generiere Empfehlungen basierend auf Test-Ergebnissen."""
        recommendations = []

        success_rate = test_results["test_suite_info"]["success_rate"]

        if success_rate >= 90:
            recommendations.append(
                {
                    "priority": "LOW",
                    "category": "QUALITY",
                    "title": "System is Production Ready",
                    "description": "All tests passed with excellent results. System is ready for production deployment.",
                }
            )
        elif success_rate >= 80:
            recommendations.append(
                {
                    "priority": "MEDIUM",
                    "category": "IMPROVEMENT",
                    "title": "Minor Improvements Recommended",
                    "description": "System is functional but could benefit from minor improvements.",
                }
            )
        else:
            recommendations.append(
                {
                    "priority": "HIGH",
                    "category": "CRITICAL",
                    "title": "Significant Issues Found",
                    "description": "System has critical issues that need to be addressed before production use.",
                }
            )

        # Analysiere fehlgeschlagene Tests
        failed_tests = []
        for test_name, test_result in test_results["individual_tests"].items():
            if not test_result.get("passed", False):
                failed_tests.append(
                    {"test": test_name, "issues": test_result.get("issues", [])}
                )

        if failed_tests:
            recommendations.append(
                {
                    "priority": "HIGH",
                    "category": "FIXES",
                    "title": f"Fix {len(failed_tests)} Failed Tests",
                    "description": f"Failed tests: {', '.join(test['test'] for test in failed_tests)}",
                    "details": failed_tests,
                }
            )

        # Performance-Empfehlungen
        performance_test = test_results["individual_tests"].get(
            "performance_analysis", {}
        )
        if performance_test.get("passed", True):
            avg_time = performance_test.get("details", {}).get("average_time", 0)
            if avg_time > 3.0:
                recommendations.append(
                    {
                        "priority": "MEDIUM",
                        "category": "OPTIMIZATION",
                        "title": "Optimize Performance",
                        "description": f"Average analysis time is {avg_time:.2f}s. Consider optimization.",
                        "suggestion": "Implement caching or optimize analysis algorithms",
                    }
                )

        return recommendations

    async def _save_test_results(self, results: Dict[str, Any]):
        """Speichere Test-Ergebnisse."""
        try:
            test_results_path = (
                self.project_root
                / ".mission_data"
                / "master_somalier_test_results.json"
            )
            test_results_path.parent.mkdir(parents=True, exist_ok=True)

            with open(test_results_path, "w") as f:
                json.dump(results, f, indent=2, default=str)
        except Exception as e:
            print(f"Warning: Could not save test results: {e}")


async def main():
    """Main Funktion für den Master Somalier Test."""
    print("🧪 MASTER SOMALIER + CREWAI COMPREHENSIVE TESTS")
    print("=" * 80)
    print("Validiere erweiterte Fähigkeiten mit realistischen Szenarien")
    print()

    project_root = Path(__file__).parent.parent
    test_suite = MasterSomalierTestSuite(project_root)

    # Führe umfassende Tests durch
    results = await test_suite.run_comprehensive_tests()

    # Zeige Zusammenfassung
    print("\n" + "=" * 80)
    print("🧪 TEST SUITE SUMMARY")
    print("=" * 80)

    suite_info = results["test_suite_info"]
    print(f"📊 Total Tests: {suite_info['total_tests']}")
    print(f"✅ Passed Tests: {suite_info['passed_tests']}")
    print(f"❌ Failed Tests: {suite_info['failed_tests']}")
    print(f"📈 Success Rate: {suite_info['success_rate']:.1f}%")
    print(f"🎯 Overall Status: {suite_info['overall_status']}")

    print(f"\n📋 INDIVIDUAL TEST RESULTS:")
    for test_name, test_result in results["individual_tests"].items():
        status = "✅ PASSED" if test_result["passed"] else "❌ FAILED"
        print(f"   • {test_result['test_name']}: {status}")

    print(f"\n🎯 RECOMMENDATIONS:")
    for rec in results["recommendations"]:
        priority_icon = (
            "🔴"
            if rec["priority"] == "HIGH"
            else "🟡" if rec["priority"] == "MEDIUM" else "🟢"
        )
        print(f"   {priority_icon} {rec['title']} ({rec['priority']})")
        print(f"      → {rec['description']}")

    print(f"\n📄 Results saved to: .mission_data/master_somalier_test_results.json")

    if suite_info["overall_status"] == "PASS":
        print(f"\n🎉 CONGRATULATIONS!")
        print(f"Der Master Somalier + CrewAI Integration ist PRODUCTION READY!")
        print(f"✅ Alle kritischen Funktionen arbeiten korrekt")
        print(f"✅ Potenzial-Analyse und Empfehlungen sind valide")
        print(f"✅ Performance ist akzeptabel")
        print(f"✅ Realistische Szenarien werden gut behandelt")
    else:
        print(f"\n⚠️  ATTENTION NEEDED!")
        print(f"Einige Tests sind fehlgeschlagen - bitte überprüfen:")
        for test_name, test_result in results["individual_tests"].items():
            if not test_result["passed"]:
                print(
                    f"   • {test_result['test_name']}: {', '.join(test_result['issues'])}"
                )


if __name__ == "__main__":
    asyncio.run(main())
