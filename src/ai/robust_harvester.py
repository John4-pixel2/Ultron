#!/usr/bin/env python3
"""
Robust Harvester - Always finds the content like a sommelier always finds the wine

Like a sommelier who always finds the wine:
- Try multiple sources
- Handle errors gracefully
- Provide alternatives
- Never give up
"""

import asyncio
import json
import logging
import time
from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, List, Optional

import aiohttp

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HarvestStrategy(Enum):
    DIRECT = "direct"
    RETRY = "retry"
    CACHE = "cache"
    ALTERNATIVE = "alternative"
    GRACEFUL_DEGRADATION = "graceful_degradation"


@dataclass
class HarvestResult:
    success: bool
    source: str
    strategy: HarvestStrategy
    data: Optional[str]
    message: str
    metadata: Dict[str, Any]


class RobustHarvester:
    """
    Like a sommelier who always finds the perfect wine:
    - Multiple sources
    - Error resilience
    - Graceful fallbacks
    - Always provides value
    """

    def __init__(self):
        self.max_retries = 3
        self.timeout = 30
        self.cache = {}
        self.alternative_sources = {
            "github.com": "raw.githubusercontent.com",
            "raw.githubusercontent.com": "github.com",
            "gitlab.com": "raw.githubusercontent.com",
        }
        self.session = None

    async def harvest_with_resilience(self, url: str) -> HarvestResult:
        """Harvest with multiple fallback strategies"""

        logger.info(f"🍷 Starting harvest for: {url}")

        # Strategy 1: Direct harvest
        result = await self._try_direct_harvest(url)
        if result.success:
            return result

        # Strategy 2: Retry with exponential backoff
        result = await self._try_retry_harvest(url)
        if result.success:
            return result

        # Strategy 3: Use cached data
        result = await self._try_cache_harvest(url)
        if result.success:
            return result

        # Strategy 4: Use alternative source
        result = await self._try_alternative_harvest(url)
        if result.success:
            return result

        # Strategy 5: Graceful degradation
        return await self._graceful_degradation(url)

    async def _try_direct_harvest(self, url: str) -> HarvestResult:
        """Direct harvest with timeout"""
        try:
            if not self.session:
                self.session = aiohttp.ClientSession()

            async with self.session.get(
                url,
                timeout=aiohttp.ClientTimeout(total=self.timeout),
                headers={"User-Agent": "AI-Manager-Sommelier/1.0"},
            ) as response:
                if response.status == 200:
                    content = await response.text()

                    # Cache successful harvest
                    self.cache[url] = {
                        "data": content,
                        "timestamp": time.time(),
                        "source": "direct",
                    }

                    logger.info(f"✅ Direct harvest successful: {url}")
                    return HarvestResult(
                        success=True,
                        source="direct",
                        strategy=HarvestStrategy.DIRECT,
                        data=content,
                        message="✅ Successfully harvested directly",
                        metadata={
                            "status_code": response.status,
                            "content_length": len(content),
                        },
                    )
                else:
                    logger.warning(
                        f"❌ Direct harvest failed with status {response.status}: {url}"
                    )
                    return HarvestResult(
                        success=False,
                        source="direct",
                        strategy=HarvestStrategy.DIRECT,
                        data=None,
                        message=f"❌ HTTP {response.status}: Failed to harvest",
                        metadata={"status_code": response.status},
                    )

        except asyncio.TimeoutError:
            logger.warning(f"⏰ Direct harvest timeout: {url}")
            return HarvestResult(
                success=False,
                source="direct",
                strategy=HarvestStrategy.DIRECT,
                data=None,
                message="⏰ Timeout: Connection took too long",
                metadata={"error": "timeout"},
            )
        except Exception as e:
            logger.warning(f"❌ Direct harvest error: {e}")
            return HarvestResult(
                success=False,
                source="direct",
                strategy=HarvestStrategy.DIRECT,
                data=None,
                message=f"❌ Error: {str(e)}",
                metadata={"error": str(e)},
            )

    async def _try_retry_harvest(self, url: str) -> HarvestResult:
        """Retry with exponential backoff"""
        for attempt in range(self.max_retries):
            try:
                # Exponential backoff: 1s, 2s, 4s
                wait_time = 2**attempt
                if attempt > 0:
                    logger.info(
                        f"⏳ Retry {attempt + 1}/{self.max_retries} for {url} (waiting {wait_time}s)"
                    )
                    await asyncio.sleep(wait_time)

                result = await self._try_direct_harvest(url)
                if result.success:
                    result.strategy = HarvestStrategy.RETRY
                    result.message = f"✅ Success after {attempt + 1} retries"
                    return result

            except Exception as e:
                logger.warning(f"❌ Retry {attempt + 1} failed: {e}")
                if attempt == self.max_retries - 1:
                    return HarvestResult(
                        success=False,
                        source="retry",
                        strategy=HarvestStrategy.RETRY,
                        data=None,
                        message=f"❌ All {self.max_retries} retries failed",
                        metadata={"error": str(e)},
                    )

        return HarvestResult(
            success=False,
            source="retry",
            strategy=HarvestStrategy.RETRY,
            data=None,
            message="❌ Retry strategy exhausted",
            metadata={},
        )

    async def _try_cache_harvest(self, url: str) -> HarvestResult:
        """Use cached data if available"""
        if url in self.cache:
            cache_entry = self.cache[url]
            cache_age = time.time() - cache_entry["timestamp"]

            # Cache is valid for 1 hour
            if cache_age < 3600:
                logger.info(f"📦 Using cached data for {url} (age: {cache_age:.0f}s)")
                return HarvestResult(
                    success=True,
                    source="cache",
                    strategy=HarvestStrategy.CACHE,
                    data=cache_entry["data"],
                    message=f"📦 Using cached data (age: {cache_age:.0f}s)",
                    metadata={
                        "cache_age": cache_age,
                        "original_source": cache_entry["source"],
                    },
                )
            else:
                logger.info(f"📦 Cache expired for {url} (age: {cache_age:.0f}s)")
                del self.cache[url]

        return HarvestResult(
            success=False,
            source="cache",
            strategy=HarvestStrategy.CACHE,
            data=None,
            message="📦 No valid cache available",
            metadata={},
        )

    async def _try_alternative_harvest(self, url: str) -> HarvestResult:
        """Try alternative source"""
        alternative = self._find_alternative_source(url)
        if alternative:
            logger.info(f"🔄 Trying alternative source: {alternative}")
            result = await self._try_direct_harvest(alternative)
            if result.success:
                result.source = "alternative"
                result.strategy = HarvestStrategy.ALTERNATIVE
                result.message = f"🔄 Used alternative source: {alternative}"
                result.metadata["original_url"] = url
                result.metadata["alternative_url"] = alternative
                return result
            else:
                logger.warning(f"❌ Alternative source failed: {alternative}")

        return HarvestResult(
            success=False,
            source="alternative",
            strategy=HarvestStrategy.ALTERNATIVE,
            data=None,
            message="🔄 No alternative source available",
            metadata={},
        )

    def _find_alternative_source(self, url: str) -> Optional[str]:
        """Find alternative source for URL"""
        # GitHub: Try raw.githubusercontent.com
        if "github.com" in url and "/blob/" in url:
            # Convert GitHub blob URL to raw URL
            raw_url = url.replace("github.com", "raw.githubusercontent.com")
            raw_url = raw_url.replace("/blob/", "/")
            return raw_url

        # Try other alternatives
        for original, alternative in self.alternative_sources.items():
            if original in url:
                return url.replace(original, alternative)

        return None

    async def _graceful_degradation(self, url: str) -> HarvestResult:
        """Graceful degradation when all else fails"""
        logger.info(f"🍷 Graceful degradation for: {url}")

        # Provide helpful alternatives
        return HarvestResult(
            success=False,
            source="none",
            strategy=HarvestStrategy.GRACEFUL_DEGRADATION,
            data=None,
            message=f"""
🍷 Sommelier Note:

Die Quelle {url} ist momentan nicht erreichbar.

**Was ich für dich tun kann:**

1. 🔄 **Später nochmal versuchen**
   → Tippe 'retry {url}'

2. 📦 **Alternative Quelle nutzen**
   → Ich suche nach ähnlichen Quellen

3. 💡 **Aus meinem Wissen antworten**
   → Ich nutze meine Knowledge Base

4. 🎯 **Anderes Ziel verfolgen**
   → Sag mir was du erreichen willst

**Meine Empfehlung:**
Beschreibe was du erreichen möchtest, dann finde ich
eine andere Quelle oder helfe dir aus meinem Wissen.

Was möchtest du tun? 🍷
""",
            metadata={
                "error_type": "complete_failure",
                "suggestions": ["retry", "alternative", "knowledge_base", "redirect"],
            },
        )

    async def close(self):
        """Close the aiohttp session"""
        if self.session:
            await self.session.close()
            self.session = None

    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_cached = len(self.cache)
        if total_cached == 0:
            return {"total_cached": 0, "cache_hit_rate": 0.0}

        cache_age_sum = sum(
            time.time() - entry["timestamp"] for entry in self.cache.values()
        )
        avg_cache_age = cache_age_sum / total_cached

        return {
            "total_cached": total_cached,
            "average_cache_age": avg_cache_age,
            "oldest_cache": min(entry["timestamp"] for entry in self.cache.values()),
            "newest_cache": max(entry["timestamp"] for entry in self.cache.values()),
        }


# Test the Robust Harvester
async def test_robust_harvester():
    """Test the robust harvester with various scenarios"""

    harvester = RobustHarvester()

    print("🍷 ROBUST HARVESTER TEST")
    print("=" * 50)

    # Test 1: Valid URL (should work)
    print("\n📋 Test 1: Valid URL")
    result1 = await harvester.harvest_with_resilience("https://httpbin.org/html")
    print(f"Success: {result1.success}")
    print(f"Strategy: {result1.strategy.value}")
    print(f"Message: {result1.message}")

    # Test 2: Invalid URL (should gracefully degrade)
    print("\n📋 Test 2: Invalid URL")
    result2 = await harvester.harvest_with_resilience(
        "https://nonexistent.example.com/test"
    )
    print(f"Success: {result2.success}")
    print(f"Strategy: {result2.strategy.value}")
    print(f"Message: {result2.message[:200]}...")

    # Test 3: Cache test
    print("\n📋 Test 3: Cache Test")
    # First call
    result3a = await harvester.harvest_with_resilience("https://httpbin.org/html")
    print(f"First call success: {result3a.success}")
    # Second call (should use cache)
    result3b = await harvester.harvest_with_resilience("https://httpbin.org/html")
    print(f"Second call success: {result3b.success}")
    print(f"Second call strategy: {result3b.strategy.value}")

    # Show cache stats
    print(f"\n📊 Cache Stats: {json.dumps(harvester.get_cache_stats(), indent=2)}")

    await harvester.close()
    print("\n✅ Robust Harvester test complete!")


if __name__ == "__main__":
    asyncio.run(test_robust_harvester())
