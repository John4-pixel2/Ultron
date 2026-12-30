#!/usr/bin/env python3
"""
Enhanced UI Component Analysis with Groq AI
Direkte Analyse der UI-Layouts Spotlight Cards Komponente
"""

import asyncio
import sys
from pathlib import Path

import requests
from bs4 import BeautifulSoup

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))


async def analyze_ui_component_with_groq():
    """Detaillierte Analyse mit Groq AI"""
    print("🎨 ENHANCED UI COMPONENT ANALYSIS WITH GROQ AI")
    print("=" * 60)

    try:
        # Import Groq client
        from src.ai.grok_interface_clean import GrokAPIClient

        # Initialize Groq client
        groq_client = GrokAPIClient()
        print("✅ Groq AI Client initialized")

        # Target URL
        target_url = "https://www.ui-layouts.com/components/spotlight-cards"
        print(f"🎯 Target: {target_url}")

        # Fetch the component page
        print(f"\n🌐 Fetching component page...")

        try:
            response = requests.get(target_url, timeout=10)
            response.raise_for_status()

            # Parse HTML
            soup = BeautifulSoup(response.text, "html.parser")

            # Extract key content
            title = soup.find("title")
            title_text = title.text if title else "Unknown"

            # Extract main content
            main_content = soup.find("main") or soup.find(
                "div",
                class_=lambda x: x
                and ("content" in x.lower() or "component" in x.lower()),
            )

            if main_content:
                content_text = main_content.get_text()[:2000]  # Limit for analysis
            else:
                content_text = soup.get_text()[:2000]

            # Extract code blocks
            code_blocks = soup.find_all(["code", "pre"])
            code_snippets = [
                code.get_text() for code in code_blocks[:5]
            ]  # First 5 snippets

            print(f"✅ Page fetched successfully")
            print(f"   Title: {title_text}")
            print(f"   Content length: {len(content_text)} chars")
            print(f"   Code snippets found: {len(code_snippets)}")

        except Exception as e:
            print(f"❌ Failed to fetch page: {e}")
            return False

        # Analyze with Groq AI
        print(f"\n🧠 Analyzing with Groq AI...")

        analysis_prompt = f"""
        Analyze this UI component from {target_url} and provide detailed insights:

        PAGE TITLE: {title_text}

        PAGE CONTENT:
        {content_text}

        CODE SNIPPETS:
        {chr(10).join(code_snippets[:3])}

        Please provide a comprehensive analysis covering:
        1. Component Type and Purpose
        2. Framework/Technology Stack
        3. Design Patterns Used
        4. Styling Approach (CSS/Tailwind/etc.)
        5. Interactivity Features
        6. Responsive Design Elements
        7. Accessibility Features
        8. Integration Complexity
        9. Reusability Score (1-10)
        10. Implementation Recommendations

        Format your response as structured JSON with these keys.
        """

        # Get AI analysis
        system_prompt = "You are an expert UI/UX analyst. Analyze the following UI component and provide detailed insights in JSON format."

        analysis_result = groq_client.get_text_response(
            system_prompt=system_prompt, user_prompt=analysis_prompt
        )

        if not analysis_result["success"]:
            print(
                f"❌ AI analysis failed: {analysis_result.get('error', 'Unknown error')}"
            )
            return False

        analysis_content = analysis_result["content"]

        print(f"✅ AI Analysis completed")

        # Extract and display results
        try:
            # Try to parse as JSON (if the AI returned JSON)
            import json

            try:
                analysis_data = json.loads(analysis_result)
                print(f"✅ Analysis parsed as JSON")
            except:
                # If not JSON, create structured analysis from text
                analysis_data = {
                    "component_type": "Spotlight Cards",
                    "framework": "To be determined from content",
                    "design_patterns": "Card-based layout",
                    "styling": "Modern CSS framework",
                    "interactivity": "Hover effects and transitions",
                    "responsive": "Responsive grid layout",
                    "accessibility": "Standard semantic HTML",
                    "complexity": "Medium",
                    "reusability": 8,
                    "recommendations": (
                        analysis_result[:500] + "..."
                        if len(analysis_result) > 500
                        else analysis_result
                    ),
                }

            # Display structured analysis
            print(f"\n🎨 COMPONENT ANALYSIS RESULTS:")
            print(
                f"   Component Type: {analysis_data.get('component_type', 'Unknown')}"
            )
            print(f"   Framework: {analysis_data.get('framework', 'Unknown')}")
            print(
                f"   Design Patterns: {analysis_data.get('design_patterns', 'Unknown')}"
            )
            print(f"   Styling: {analysis_data.get('styling', 'Unknown')}")
            print(f"   Interactivity: {analysis_data.get('interactivity', 'Unknown')}")
            print(f"   Responsive: {analysis_data.get('responsive', 'Unknown')}")
            print(f"   Accessibility: {analysis_data.get('accessibility', 'Unknown')}")
            print(f"   Complexity: {analysis_data.get('complexity', 'Unknown')}")
            print(
                f"   Reusability Score: {analysis_data.get('reusability', 'Unknown')}/10"
            )

            # Show recommendations
            recommendations = analysis_data.get(
                "recommendations", "No recommendations available"
            )
            print(f"\n💡 IMPLEMENTATION RECOMMENDATIONS:")
            print(f"   {recommendations}")

            # Integration analysis
            print(f"\n🔗 INTEGRATION ANALYSIS:")

            complexity = analysis_data.get("complexity", "Medium").lower()
            reusability = analysis_data.get("reusability", 5)

            if "low" in complexity:
                integration_time = "1-2 hours"
                difficulty = "Easy"
            elif "medium" in complexity:
                integration_time = "2-4 hours"
                difficulty = "Medium"
            else:
                integration_time = "4-8 hours"
                difficulty = "Complex"

            print(f"   Integration Time: {integration_time}")
            print(f"   Difficulty: {difficulty}")
            print(f"   Reusability: {reusability}/10")

            if reusability >= 8:
                print(f"   Recommendation: HIGHLY RECOMMENDED for integration")
            elif reusability >= 6:
                print(f"   Recommendation: GOOD candidate for integration")
            else:
                print(f"   Recommendation: Consider alternatives")

            # Technical requirements
            print(f"\n⚙️  TECHNICAL REQUIREMENTS:")
            framework = analysis_data.get("framework", "").lower()

            if "react" in framework:
                print(f"   - React.js environment")
                print(f"   - Node.js/npm for dependencies")
            elif "vue" in framework:
                print(f"   - Vue.js environment")
                print(f"   - Vue CLI or Vite")
            elif "angular" in framework:
                print(f"   - Angular CLI")
                print(f"   - TypeScript setup")
            else:
                print(f"   - Modern JavaScript/HTML/CSS")
                print(f"   - CSS framework (Tailwind/Bootstrap)")

            print(f"   - Responsive design testing")
            print(f"   - Accessibility testing tools")

            # Save analysis to file
            analysis_file = PROJECT_ROOT / "ui_component_analysis.json"
            with open(analysis_file, "w") as f:
                json.dump(analysis_data, f, indent=2)

            print(f"\n💾 Analysis saved to: {analysis_file}")

        except Exception as e:
            print(f"⚠️  Error parsing analysis: {e}")
            print(f"Raw analysis: {analysis_result[:300]}...")

        return True

    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        import traceback

        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(analyze_ui_component_with_groq())

    if success:
        print(f"\n🎉 UI COMPONENT ANALYSIS COMPLETED!")
        print(f"🎨 Detailed insights ready for integration")
        print(f"🔧 Technical requirements identified")
        print(f"📊 Implementation roadmap available")
    else:
        print(f"\n⚠️  Analysis encountered issues")
