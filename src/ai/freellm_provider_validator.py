#!/usr/bin/env python3
"""
FreeLLM Provider Validator

Paralleles Testen und Validieren aller FreeLLM Provider.
Misst Geschwindigkeit, Qualität und Verfügbarkeit.
"""

import asyncio
import json
import logging
import time
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

import aiohttp

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ProviderStatus(Enum):
    """Status eines Providers."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    FAILED = "failed"
    TIMEOUT = "timeout"


@dataclass
class ProviderConfig:
    """Konfiguration eines Providers."""
    name: str
    platform: str
    model: str
    base_url: str
    api_key: str
    description: str = ""


@dataclass
class TestResult:
    """Ergebnis eines Provider-Tests."""
    provider_name: str
    model: str
    status: ProviderStatus
    success: bool
    response_time_ms: float
    content: Optional[str] = None
    error_message: Optional[str] = None
    tokens_used: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ValidatorReport:
    """Zusammenfassender Bericht aller Tests."""
    timestamp: datetime
    total_providers: int
    successful: int
    failed: int
    results: List[TestResult]
    fastest_provider: Optional[str] = None
    fastest_time_ms: Optional[float] = None
    recommendations: List[str] = field(default_factory=list)


class FreeLLMProviderValidator:
    """
    Validator für FreeLLM Provider.
    
    Testet alle Provider parallel und sammelt Metriken.
    """

    def __init__(self, freellm_url: str = "http://localhost:3001/v1/chat/completions",
                 freellm_api_key: str = "freellmapi-124b2fda5e49f9ddbe365d21dd9bb37c8118deec68183de7"):
        self.freellm_url = freellm_url
        self.freellm_api_key = freellm_api_key
        self.providers: List[ProviderConfig] = []
        self.test_prompts = [
            "Sag Hallo in einem Wort.",
            "Was ist 2+2?",
            "Erkläre Python in einem Satz.",
        ]
        self._load_providers()

    def _load_providers(self):
        """Lade Provider-Konfiguration basierend auf FreeLLM Setup."""
        # Basierend auf FREELLM_SETUP_GUIDE.md
        self.providers = [
            ProviderConfig(
                name="Groq",
                platform="groq",
                model="auto",
                base_url=self.freellm_url,
                api_key=self.freellm_api_key,
                description="Sehr schnell, kostenlos"
            ),
            ProviderConfig(
                name="Mistral",
                platform="mistral",
                model="auto",
                base_url=self.freellm_url,
                api_key=self.freellm_api_key,
                description="High quality"
            ),
            ProviderConfig(
                name="DeepSeek",
                platform="deepseek",
                model="deepseek-chat",
                base_url=self.freellm_url,
                api_key=self.freellm_api_key,
                description="Direkte DeepSeek API"
            ),
            ProviderConfig(
                name="OpenRouter",
                platform="openrouter",
                model="auto",
                base_url=self.freellm_url,
                api_key=self.freellm_api_key,
                description="Aggregator mit vielen Modellen"
            ),
            ProviderConfig(
                name="AI Horde",
                platform="aihorde",
                model="Qwen/Qwen3.8-Flash-Next",
                base_url=self.freellm_url,
                api_key=self.freellm_api_key,
                description="Kostenlos, Community-betrieben"
            ),
            ProviderConfig(
                name="Pollinations",
                platform="pollinations",
                model="auto",
                base_url=self.freellm_url,
                api_key=self.freellm_api_key,
                description="Keyless, kostenlos"
            ),
        ]

    async def test_provider(self, provider: ProviderConfig, prompt: str) -> TestResult:
        """Teste einen einzelnen Provider mit einem Prompt."""
        start_time = time.time()
        
        headers = {
            "Authorization": f"Bearer {provider.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": provider.model,
            "messages": [
                {"role": "system", "content": "Du bist ein hilfreicher Assistent."},
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 50,
            "temperature": 0.7
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    provider.base_url,
                    headers=headers,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    response_time_ms = (time.time() - start_time) * 1000
                    
                    if response.status == 200:
                        data = await response.json()
                        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                        tokens_used = data.get("usage", {}).get("total_tokens")
                        
                        return TestResult(
                            provider_name=provider.name,
                            model=provider.model,
                            status=ProviderStatus.HEALTHY,
                            success=True,
                            response_time_ms=response_time_ms,
                            content=content,
                            tokens_used=tokens_used,
                            metadata={
                                "platform": provider.platform,
                                "description": provider.description,
                                "prompt": prompt
                            }
                        )
                    else:
                        error_text = await response.text()
                        return TestResult(
                            provider_name=provider.name,
                            model=provider.model,
                            status=ProviderStatus.FAILED,
                            success=False,
                            response_time_ms=response_time_ms,
                            error_message=f"HTTP {response.status}: {error_text}",
                            metadata={
                                "platform": provider.platform,
                                "prompt": prompt
                            }
                        )
                        
        except asyncio.TimeoutError:
            response_time_ms = (time.time() - start_time) * 1000
            return TestResult(
                provider_name=provider.name,
                model=provider.model,
                status=ProviderStatus.TIMEOUT,
                success=False,
                response_time_ms=response_time_ms,
                error_message="Request timeout",
                metadata={
                    "platform": provider.platform,
                    "prompt": prompt
                }
            )
        except Exception as e:
            response_time_ms = (time.time() - start_time) * 1000
            return TestResult(
                provider_name=provider.name,
                model=provider.model,
                status=ProviderStatus.FAILED,
                success=False,
                response_time_ms=response_time_ms,
                error_message=str(e),
                metadata={
                    "platform": provider.platform,
                    "prompt": prompt
                }
            )

    async def test_all_providers_parallel(self, prompt: str) -> List[TestResult]:
        """Teste alle Provider parallel mit demselben Prompt."""
        logger.info(f"🚀 Testing {len(self.providers)} providers in parallel...")
        logger.info(f"📝 Prompt: {prompt}")
        
        tasks = []
        for provider in self.providers:
            task = self.test_provider(provider, prompt)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks)
        
        successful = sum(1 for r in results if r.success)
        logger.info(f"✅ Results: {successful}/{len(results)} successful")
        
        return results

    async def run_full_validation(self) -> ValidatorReport:
        """Führe vollständige Validierung mit allen Test-Prompts durch."""
        logger.info("🔬 Starting full FreeLLM Provider Validation")
        logger.info("=" * 80)
        
        all_results = []
        
        for i, prompt in enumerate(self.test_prompts, 1):
            logger.info(f"\n--- Test {i}/{len(self.test_prompts)} ---")
            results = await self.test_all_providers_parallel(prompt)
            all_results.extend(results)
            
            # Kurze Pause zwischen Tests
            await asyncio.sleep(1)
        
        # Analysiere Ergebnisse
        successful_results = [r for r in all_results if r.success]
        failed_results = [r for r in all_results if not r.success]
        
        # Finde schnellsten Provider
        fastest = None
        fastest_time = float('inf')
        for result in successful_results:
            if result.response_time_ms < fastest_time:
                fastest_time = result.response_time_ms
                fastest = result.provider_name
        
        # Generiere Empfehlungen
        recommendations = self._generate_recommendations(all_results)
        
        report = ValidatorReport(
            timestamp=datetime.now(),
            total_providers=len(self.providers),
            successful=len(set(r.provider_name for r in successful_results)),
            failed=len(set(r.provider_name for r in failed_results)),
            results=all_results,
            fastest_provider=fastest,
            fastest_time_ms=fastest_time,
            recommendations=recommendations
        )
        
        return report

    def _generate_recommendations(self, results: List[TestResult]) -> List[str]:
        """Generiere Empfehlungen basierend auf Test-Ergebnissen."""
        recommendations = []
        
        # Gruppiere nach Provider
        provider_stats = {}
        for result in results:
            if result.provider_name not in provider_stats:
                provider_stats[result.provider_name] = {
                    "success_count": 0,
                    "total_count": 0,
                    "avg_time_ms": 0,
                    "times": []
                }
            
            provider_stats[result.provider_name]["total_count"] += 1
            if result.success:
                provider_stats[result.provider_name]["success_count"] += 1
                provider_stats[result.provider_name]["times"].append(result.response_time_ms)
        
        # Berechne durchschnittliche Zeiten
        for provider, stats in provider_stats.items():
            if stats["times"]:
                stats["avg_time_ms"] = sum(stats["times"]) / len(stats["times"])
        
        # Empfehlungen generieren
        for provider, stats in sorted(
            provider_stats.items(),
            key=lambda x: x[1]["avg_time_ms"] if x[1]["avg_time_ms"] > 0 else float('inf')
        ):
            success_rate = (stats["success_count"] / stats["total_count"]) * 100
            if success_rate == 100 and stats["avg_time_ms"] > 0:
                recommendations.append(
                    f"✅ {provider}: 100% Verfügbarkeit, {stats['avg_time_ms']:.0f}ms avg"
                )
            elif success_rate >= 80:
                recommendations.append(
                    f"⚠️  {provider}: {success_rate:.0f}% Verfügbarkeit, {stats['avg_time_ms']:.0f}ms avg"
                )
            else:
                recommendations.append(
                    f"❌ {provider}: {success_rate:.0f}% Verfügbarkeit - nicht empfohlen"
                )
        
        return recommendations

    def print_report(self, report: ValidatorReport):
        """Drucke den Validator-Bericht."""
        print("\n" + "=" * 80)
        print("📊 FREELLM PROVIDER VALIDATION REPORT")
        print("=" * 80)
        print(f"🕐 Timestamp: {report.timestamp.isoformat()}")
        print(f"📈 Total Providers: {report.total_providers}")
        print(f"✅ Successful: {report.successful}")
        print(f"❌ Failed: {report.failed}")
        
        if report.fastest_provider:
            print(f"⚡ Fastest: {report.fastest_provider} ({report.fastest_time_ms:.0f}ms)")
        
        print("\n" + "-" * 80)
        print("📋 DETAILED RESULTS")
        print("-" * 80)
        
        # Gruppiere nach Provider
        provider_results = {}
        for result in report.results:
            if result.provider_name not in provider_results:
                provider_results[result.provider_name] = []
            provider_results[result.provider_name].append(result)
        
        for provider, results in provider_results.items():
            success_count = sum(1 for r in results if r.success)
            avg_time = sum(r.response_time_ms for r in results if r.success) / max(1, success_count)
            
            print(f"\n🔹 {provider}")
            print(f"   Success Rate: {success_count}/{len(results)} ({success_count/len(results)*100:.0f}%)")
            if avg_time > 0:
                print(f"   Avg Response Time: {avg_time:.0f}ms")
            
            for result in results[:2]:  # Zeige nur erste 2 Ergebnisse
                status_icon = "✅" if result.success else "❌"
                print(f"   {status_icon} {result.response_time_ms:.0f}ms - {result.metadata.get('prompt', 'N/A')[:30]}...")
                if not result.success and result.error_message:
                    print(f"      Error: {result.error_message[:50]}...")
        
        print("\n" + "-" * 80)
        print("💡 RECOMMENDATIONS")
        print("-" * 80)
        for rec in report.recommendations:
            print(f"   {rec}")
        
        print("\n" + "=" * 80)

    def save_report(self, report: ValidatorReport, output_path: Optional[Path] = None):
        """Speichere den Bericht als JSON."""
        if output_path is None:
            output_path = Path(__file__).parent.parent.parent / "data" / "freellm_validation_report.json"
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        report_dict = {
            "timestamp": report.timestamp.isoformat(),
            "total_providers": report.total_providers,
            "successful": report.successful,
            "failed": report.failed,
            "fastest_provider": report.fastest_provider,
            "fastest_time_ms": report.fastest_time_ms,
            "recommendations": report.recommendations,
            "results": [
                {
                    "provider_name": r.provider_name,
                    "model": r.model,
                    "status": r.status.value,
                    "success": r.success,
                    "response_time_ms": r.response_time_ms,
                    "content": r.content,
                    "error_message": r.error_message,
                    "tokens_used": r.tokens_used,
                    "metadata": r.metadata
                }
                for r in report.results
            ]
        }
        
        with open(output_path, 'w') as f:
            json.dump(report_dict, f, indent=2)
        
        logger.info(f"💾 Report saved to {output_path}")


async def main():
    """Hauptfunktion zum Ausführen des Validators."""
    validator = FreeLLMProviderValidator()
    
    # Führe vollständige Validierung durch
    report = await validator.run_full_validation()
    
    # Drucke Bericht
    validator.print_report(report)
    
    # Speichere Bericht
    validator.save_report(report)
    
    return report


if __name__ == "__main__":
    asyncio.run(main())
