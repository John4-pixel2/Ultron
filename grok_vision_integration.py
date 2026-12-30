#!/usr/bin/env python3
"""
🤖 GROK VISION INTEGRATION
============================

Integration von Grok Vision API für fortgeschrittene Bild- und Inhaltsanalyse.
Unterstützung bei Masterschool Automation mit Computer Vision.
"""

import json
import time
import base64
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import requests
from PIL import Image
import io

class GrokVisionIntegration:
    """
    🤖 Grok Vision Integration
    
    Fortgeschrittene Bild- und Inhaltsanalyse:
    1. Screenshot Analysis
    2. Content Recognition
    3. Course Identification
    4. Technical vs Career Classification
    5. Interactive Element Detection
    """
    
    def __init__(self):
        self.workspace_path = Path.cwd()
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Grok API configuration
        self.grok_api_key = os.environ.get("GROK_API_KEY")
        self.grok_api_url = "https://api.x.ai/v1/chat/completions"
        
        # Vision analysis state
        self.vision_state = {
            "api_available": False,
            "screenshots_analyzed": [],
            "course_identifications": [],
            "content_classifications": [],
            "technical_elements_detected": [],
            "career_elements_detected": [],
            "vision_analysis_complete": False
        }
        
        # Analysis capabilities
        self.analysis_capabilities = {
            "screenshot_analysis": {
                "course_title_extraction": True,
                "navigation_element_detection": True,
                "interactive_button_identification": True,
                "content_area_recognition": True
            },
            "content_classification": {
                "technical_vs_career": True,
                "software_topic_detection": True,
                "difficulty_level_assessment": True,
                "learning_objective_analysis": True
            },
            "element_detection": {
                "buttons": True,
                "links": True,
                "forms": True,
                "quiz_elements": True,
                "progress_indicators": True
            }
        }
        
        # Check API availability
        self.check_grok_availability()
    
    def check_grok_availability(self):
        """Check if Grok API is available"""
        try:
            if not self.grok_api_key:
                print("❌ GROK_API_KEY nicht gefunden")
                self.vision_state["api_available"] = False
                return False
            
            # Test API connection
            headers = {
                "Authorization": f"Bearer {self.grok_api_key}",
                "Content-Type": "application/json"
            }
            
            test_payload = {
                "model": "grok-vision-beta",
                "messages": [
                    {
                        "role": "user",
                        "content": "Test connection"
                    }
                ],
                "max_tokens": 10
            }
            
            response = requests.post(self.grok_api_url, headers=headers, json=test_payload, timeout=10)
            
            if response.status_code == 200:
                self.vision_state["api_available"] = True
                print("✅ Grok Vision API verfügbar")
                return True
            else:
                print(f"❌ Grok API Fehler: {response.status_code}")
                self.vision_state["api_available"] = False
                return False
                
        except Exception as e:
            print(f"❌ Grok API Check Fehler: {e}")
            self.vision_state["api_available"] = False
            return False
    
    def analyze_screenshot(self, screenshot_path: str) -> Dict:
        """Analyze screenshot with Grok Vision"""
        try:
            if not self.vision_state["api_available"]:
                return {"error": "Grok API nicht verfügbar"}
            
            print(f"🤖 Analyzing screenshot: {screenshot_path}")
            
            # Read and encode image
            with open(screenshot_path, "rb") as image_file:
                image_data = image_file.read()
                base64_image = base64.b64encode(image_data).decode('utf-8')
            
            # Prepare vision analysis prompt
            vision_prompt = """
            Analyze this Masterschool screenshot and provide:
            
            1. Course Information:
            - Course titles and codes (SE101, SE103, etc.)
            - Lesson topics and duration
            - Navigation elements and buttons
            
            2. Content Classification:
            - Is this technical/software content or career/professional content?
            - Specific technical topics mentioned (programming, databases, etc.)
            - Career-related topics (CV, LinkedIn, job search)
            
            3. Interactive Elements:
            - Buttons (Complete, Continue, Next, Submit)
            - Links and navigation elements
            - Quiz elements (radio buttons, checkboxes)
            - Progress indicators
            
            4. Technical Assessment:
            - Difficulty level (beginner, intermediate, advanced)
            - Prerequisites required
            - Learning objectives
            
            Return analysis in JSON format with confidence scores.
            """
            
            # Prepare API request
            headers = {
                "Authorization": f"Bearer {self.grok_api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": "grok-vision-beta",
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": vision_prompt
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{base64_image}"
                                }
                            }
                        ]
                    }
                ],
                "max_tokens": 1000,
                "temperature": 0.1
            }
            
            # Make API request
            response = requests.post(self.grok_api_url, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                analysis_text = result["choices"][0]["message"]["content"]
                
                # Parse analysis
                analysis = self.parse_vision_analysis(analysis_text)
                
                # Store result
                analysis_result = {
                    "screenshot_path": screenshot_path,
                    "analysis": analysis,
                    "raw_response": analysis_text,
                    "timestamp": datetime.now().isoformat()
                }
                
                self.vision_state["screenshots_analyzed"].append(analysis_result)
                
                print(f"✅ Screenshot analysis complete")
                return analysis_result
                
            else:
                error_msg = f"API Error: {response.status_code} - {response.text}"
                print(f"❌ {error_msg}")
                return {"error": error_msg}
                
        except Exception as e:
            error_msg = f"Screenshot analysis error: {e}"
            print(f"❌ {error_msg}")
            return {"error": error_msg}
    
    def parse_vision_analysis(self, analysis_text: str) -> Dict:
        """Parse vision analysis text into structured data"""
        try:
            # Try to extract JSON from response
            import re
            
            # Look for JSON patterns
            json_patterns = [
                r'\{[\s\S]*\}',  # Complete JSON object
                r'"course_info":\s*\{[^}]*\}',  # Course info section
                r'"content_classification":\s*\{[^}]*\}',  # Content classification
                r'"interactive_elements":\s*\[[^\]]*\]',  # Interactive elements
            ]
            
            parsed_data = {
                "course_info": {},
                "content_classification": {},
                "interactive_elements": [],
                "technical_assessment": {},
                "confidence_scores": {}
            }
            
            for pattern in json_patterns:
                matches = re.findall(pattern, analysis_text)
                for match in matches:
                    try:
                        data = json.loads(match)
                        parsed_data.update(data)
                    except:
                        continue
            
            # If JSON parsing failed, extract key information manually
            if not parsed_data.get("course_info"):
                parsed_data = self.extract_manual_analysis(analysis_text)
            
            return parsed_data
            
        except Exception as e:
            print(f"   ⚠️ Analysis parsing error: {e}")
            return {
                "course_info": {"error": "parsing_failed"},
                "content_classification": {"error": "parsing_failed"},
                "interactive_elements": [],
                "technical_assessment": {"error": "parsing_failed"},
                "confidence_scores": {"overall": 0.0}
            }
    
    def extract_manual_analysis(self, analysis_text: str) -> Dict:
        """Extract analysis manually when JSON parsing fails"""
        try:
            lines = analysis_text.split('\n')
            
            course_info = {}
            content_classification = {}
            interactive_elements = []
            technical_assessment = {}
            
            current_section = None
            
            for line in lines:
                line = line.strip()
                
                # Detect sections
                if "course information" in line.lower():
                    current_section = "course_info"
                elif "content classification" in line.lower():
                    current_section = "content_classification"
                elif "interactive elements" in line.lower():
                    current_section = "interactive_elements"
                elif "technical assessment" in line.lower():
                    current_section = "technical_assessment"
                
                # Extract information based on section
                if current_section == "course_info" and ":" in line:
                    key, value = line.split(":", 1)
                    course_info[key.strip()] = value.strip()
                
                elif current_section == "content_classification":
                    if "technical" in line.lower() and "software" in line.lower():
                        content_classification["content_type"] = "technical_software"
                    elif "career" in line.lower() or "professional" in line.lower():
                        content_classification["content_type"] = "career_professional"
                
                elif current_section == "interactive_elements":
                    if any(word in line.lower() for word in ["button", "link", "quiz"]):
                        interactive_elements.append(line)
                
                elif current_section == "technical_assessment":
                    if "difficulty" in line.lower():
                        technical_assessment["difficulty_level"] = line
            
            return {
                "course_info": course_info,
                "content_classification": content_classification,
                "interactive_elements": interactive_elements,
                "technical_assessment": technical_assessment,
                "confidence_scores": {"overall": 0.7}  # Default confidence
            }
            
        except Exception as e:
            print(f"   ⚠️ Manual extraction error: {e}")
            return {"error": "manual_extraction_failed"}
    
    def analyze_all_screenshots(self) -> Dict:
        """Analyze all screenshots in workspace"""
        try:
            print("🤖 ANALYZING ALL SCREENSHOTS")
            print("=" * 40)
            
            # Find all screenshots
            screenshot_files = list(self.workspace_path.glob("*.png"))
            screenshot_files.extend(self.workspace_path.glob("*.jpg"))
            screenshot_files.extend(self.workspace_path.glob("*.jpeg"))
            
            print(f"📸 Found {len(screenshot_files)} screenshots")
            
            analysis_results = []
            
            for i, screenshot_path in enumerate(screenshot_files, 1):
                print(f"\n📸 Analyzing screenshot {i}/{len(screenshot_files)}")
                
                result = self.analyze_screenshot(str(screenshot_path))
                
                if "error" not in result:
                    analysis_results.append(result)
                    print(f"   ✅ Analysis successful")
                else:
                    print(f"   ❌ Analysis failed: {result['error']}")
            
            # Process collective results
            collective_analysis = self.process_collective_results(analysis_results)
            
            print(f"\n📊 COLLECTIVE ANALYSIS:")
            print(f"   📸 Screenshots analyzed: {len(analysis_results)}")
            print(f"   💻 Technical content: {len(collective_analysis['technical_courses'])}")
            print(f"   💼 Career content: {len(collective_analysis['career_courses'])}")
            print(f"   🔗 Interactive elements: {len(collective_analysis['interactive_elements'])}")
            
            return collective_analysis
            
        except Exception as e:
            print(f"❌ Screenshot batch analysis error: {e}")
            return {"error": str(e)}
    
    def process_collective_results(self, analysis_results: List[Dict]) -> Dict:
        """Process collective analysis results"""
        try:
            technical_courses = []
            career_courses = []
            interactive_elements = []
            course_identifications = []
            
            for result in analysis_results:
                analysis = result["analysis"]
                
                # Course identification
                if analysis.get("course_info"):
                    course_info = analysis["course_info"]
                    course_identifications.append({
                        "screenshot": result["screenshot_path"],
                        "course_info": course_info
                    })
                
                # Content classification
                content_class = analysis.get("content_classification", {})
                content_type = content_class.get("content_type", "unknown")
                
                if content_type == "technical_software":
                    technical_courses.append(result["screenshot_path"])
                elif content_type == "career_professional":
                    career_courses.append(result["screenshot_path"])
                
                # Interactive elements
                interactive = analysis.get("interactive_elements", [])
                interactive_elements.extend(interactive)
            
            collective_analysis = {
                "technical_courses": technical_courses,
                "career_courses": career_courses,
                "interactive_elements": interactive_elements,
                "course_identifications": course_identifications,
                "total_screenshots": len(analysis_results)
            }
            
            # Update state
            self.vision_state["course_identifications"] = course_identifications
            self.vision_state["technical_elements_detected"] = technical_courses
            self.vision_state["career_elements_detected"] = career_courses
            
            return collective_analysis
            
        except Exception as e:
            print(f"❌ Collective processing error: {e}")
            return {"error": str(e)}
    
    def generate_vision_insights(self) -> Dict:
        """Generate insights from vision analysis"""
        try:
            print("\n🧠 GENERATING VISION INSIGHTS")
            print("=" * 40)
            
            if not self.vision_state["api_available"]:
                return {"error": "Grok API nicht verfügbar"}
            
            # Prepare insights prompt
            insights_prompt = f"""
            Based on the Masterschool screenshot analysis results:
            
            Technical courses found: {len(self.vision_state['technical_elements_detected'])}
            Career courses found: {len(self.vision_state['career_elements_detected'])}
            Course identifications: {len(self.vision_state['course_identifications'])}
            
            Provide strategic insights for:
            1. How to find more technical software courses
            2. Better navigation patterns for technical content
            3. Distinguishing technical vs career content
            4. Recommended automation strategies
            5. Potential course URLs and access patterns
            
            Return actionable recommendations in JSON format.
            """
            
            headers = {
                "Authorization": f"Bearer {self.grok_api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": "grok-beta",
                "messages": [
                    {
                        "role": "user",
                        "content": insights_prompt
                    }
                ],
                "max_tokens": 1000,
                "temperature": 0.3
            }
            
            response = requests.post(self.grok_api_url, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                insights_text = result["choices"][0]["message"]["content"]
                
                insights = {
                    "insights_text": insights_text,
                    "timestamp": datetime.now().isoformat(),
                    "based_on_analysis": {
                        "technical_courses": len(self.vision_state['technical_elements_detected']),
                        "career_courses": len(self.vision_state['career_elements_detected']),
                        "total_analyzed": len(self.vision_state['screenshots_analyzed'])
                    }
                }
                
                print("✅ Vision insights generated")
                return insights
                
            else:
                error_msg = f"Insights API Error: {response.status_code}"
                print(f"❌ {error_msg}")
                return {"error": error_msg}
                
        except Exception as e:
            error_msg = f"Vision insights error: {e}"
            print(f"❌ {error_msg}")
            return {"error": error_msg}
    
    def save_vision_results(self):
        """Save vision analysis results"""
        try:
            results = {
                "session_id": self.session_id,
                "timestamp": datetime.now().isoformat(),
                "vision_state": self.vision_state,
                "analysis_capabilities": self.analysis_capabilities
            }
            
            filename = f"grok_vision_analysis_{self.session_id}.json"
            filepath = self.workspace_path / filename
            
            with open(filepath, 'w') as f:
                json.dump(results, f, indent=2)
            
            print(f"\n💾 Vision results saved: {filename}")
            return str(filepath)
            
        except Exception as e:
            print(f"❌ Save results error: {e}")
            return None
    
    def run_vision_integration(self):
        """Run complete vision integration"""
        try:
            print("🤖 STARTING GROK VISION INTEGRATION")
            print("🎯 Fortgeschrittene Bild- und Inhaltsanalyse")
            
            # Phase 1: API Check
            print("\n🔌 Phase 1: API Availability...")
            if not self.vision_state["api_available"]:
                print("❌ Grok Vision API nicht verfügbar")
                return False
            
            # Phase 2: Screenshot Analysis
            print("\n📸 Phase 2: Screenshot Analysis...")
            analysis_results = self.analyze_all_screenshots()
            
            # Phase 3: Vision Insights
            print("\n🧠 Phase 3: Vision Insights...")
            insights = self.generate_vision_insights()
            
            # Phase 4: Save Results
            print("\n💾 Phase 4: Save Results...")
            self.save_vision_results()
            
            # Update state
            self.vision_state["vision_analysis_complete"] = True
            
            print(f"\n🎉 GROK VISION INTEGRATION COMPLETE!")
            print(f"📸 Screenshots analyzed: {len(self.vision_state['screenshots_analyzed'])}")
            print(f"💻 Technical content: {len(self.vision_state['technical_elements_detected'])}")
            print(f"💼 Career content: {len(self.vision_state['career_elements_detected'])}")
            
            return True
            
        except Exception as e:
            print(f"❌ Vision integration error: {e}")
            return False

def main():
    """Main Execution"""
    import os
    vision = GrokVisionIntegration()
    vision.run_vision_integration()

if __name__ == "__main__":
    main()
