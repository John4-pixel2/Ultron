#!/usr/bin/env python3
"""
💻 SOFTWARE COURSE CLASSIFIER
=============================

Intelligente Unterscheidung zwischen Software- und Career-Kursen.
Technical vs Career Content Detection mit semantischer Analyse.
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Tuple

class SoftwareCourseClassifier:
    """
    💻 Software Course Classifier
    
    Intelligente Klassifizierung von Masterschool Kursen:
    1. Technical Content Detection
    2. Career Content Filtering
    3. Semantic Analysis
    4. Pattern Recognition
    5. Context Classification
    """
    
    def __init__(self):
        self.workspace_path = Path.cwd()
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Technical keywords and patterns
        self.technical_keywords = {
            "programming": [
                "python", "javascript", "java", "c++", "c#", "ruby", "php", "go", "rust",
                "html", "css", "sql", "nosql", "mongodb", "mysql", "postgresql",
                "react", "vue", "angular", "nodejs", "express", "django", "flask",
                "algorithm", "data structure", "api", "rest", "graphql", "json", "xml"
            ],
            "software_engineering": [
                "software development", "coding", "programming", "development",
                "software engineering", "web development", "mobile development",
                "backend", "frontend", "fullstack", "devops", "agile", "scrum"
            ],
            "computer_science": [
                "computer science", "cs", "computing", "technology", "tech",
                "database", "network", "security", "cybersecurity", "cloud",
                "aws", "azure", "gcp", "docker", "kubernetes", "git", "github"
            ],
            "technical_skills": [
                "debugging", "testing", "unit testing", "integration", "deployment",
                "version control", "code review", "refactoring", "optimization",
                "performance", "scalability", "architecture", "design patterns"
            ]
        }
        
        # Career keywords and patterns
        self.career_keywords = {
            "job_search": [
                "resume", "cv", "curriculum vitae", "cover letter", "job application",
                "interview", "job search", "career", "employment", "hiring", "recruitment",
                "resume checklist", "contact information", "personal statement", "work experience",
                "volunteering", "references", "gaps in your cv"
            ],
            "professional_development": [
                "linkedin", "networking", "personal brand", "professional profile",
                "career development", "soft skills", "communication", "leadership",
                "linkedin checklist", "custom url", "linkedin headline", "professional bio",
                "profile photo", "background photo", "connections", "endorsements"
            ],
            "workplace": [
                "volunteering", "work experience", "internship", "portfolio",
                "references", "recommendations", "skills", "certifications",
                "education", "featured", "additional sections"
            ]
        }
        
        # Software course patterns (SE codes)
        self.software_course_patterns = {
            "foundational": ["SE101", "SE103", "SE106"],
            "intermediate": ["SE201", "SE202", "SE203", "SE204"],
            "advanced": ["SE301", "SE302", "SE303", "SE304"],
            "project": ["SE401", "SE402", "SE403"]
        }
        
        # Classification results
        self.classification_results = {
            "total_courses_analyzed": 0,
            "software_courses": [],
            "career_courses": [],
            "uncertain_courses": [],
            "classification_confidence": {},
            "analysis_timestamp": None
        }
    
    def classify_course(self, course_data: Dict) -> Tuple[str, float, Dict]:
        """Classify a single course as Software, Career, or Uncertain"""
        try:
            title = course_data.get("title", "").lower()
            content = course_data.get("content_extracted", {})
            
            # Calculate technical score
            technical_score = self.calculate_technical_score(title, content)
            
            # Calculate career score
            career_score = self.calculate_career_score(title, content)
            
            # Determine classification
            if technical_score > career_score and technical_score > 0.3:
                classification = "software"
                confidence = technical_score
            elif career_score > technical_score and career_score > 0.3:
                classification = "career"
            else:
                classification = "uncertain"
                confidence = max(technical_score, career_score)
            
            # Detailed analysis
            analysis = {
                "technical_score": technical_score,
                "career_score": career_score,
                "technical_keywords_found": self.find_keywords(title, content, self.technical_keywords),
                "career_keywords_found": self.find_keywords(title, content, self.career_keywords),
                "se_code_match": self.check_se_code_match(title),
                "content_indicators": self.analyze_content_indicators(content)
            }
            
            return classification, confidence, analysis
            
        except Exception as e:
            return "uncertain", 0.0, {"error": str(e)}
    
    def calculate_technical_score(self, title: str, content: Dict) -> float:
        """Calculate technical content score"""
        score = 0.0
        
        # Title analysis
        title_lower = title.lower()
        for category, keywords in self.technical_keywords.items():
            for keyword in keywords:
                if keyword in title_lower:
                    score += 0.3
        
        # Content analysis
        if content.get("headers"):
            for header in content["headers"]:
                header_text = header.get("text", "").lower()
                for category, keywords in self.technical_keywords.items():
                    for keyword in keywords:
                        if keyword in header_text:
                            score += 0.2
        
        if content.get("lists"):
            for list_item in content["lists"]:
                for item in list_item.get("items", []):
                    item_text = item.lower()
                    for category, keywords in self.technical_keywords.items():
                        for keyword in keywords:
                            if keyword in item_text:
                                score += 0.1
        
        # SE code bonus (but exclude career courses with SE codes)
        se_match = self.check_se_code_match(title)
        if se_match:
            # Special case: SE106.4 is a career course
            if se_match.get("code") == "SE106" and "cv" in title_lower and "linkedin" in title_lower:
                score -= 0.2  # Penalize this as career course
            else:
                score += 0.4
        
        return min(score, 1.0)
    
    def calculate_career_score(self, title: str, content: Dict) -> float:
        """Calculate career content score"""
        score = 0.0
        
        # Title analysis
        title_lower = title.lower()
        for category, keywords in self.career_keywords.items():
            for keyword in keywords:
                if keyword in title_lower:
                    score += 0.3
        
        # Content analysis
        if content.get("headers"):
            for header in content["headers"]:
                header_text = header.get("text", "").lower()
                for category, keywords in self.career_keywords.items():
                    for keyword in keywords:
                        if keyword in header_text:
                            score += 0.2
        
        if content.get("lists"):
            for list_item in content["lists"]:
                for item in list_item.get("items", []):
                    item_text = item.lower()
                    for category, keywords in self.career_keywords.items():
                        for keyword in keywords:
                            if keyword in item_text:
                                score += 0.1
        
        # Career-specific indicators
        if "cv" in title_lower or "resume" in title_lower or "linkedin" in title_lower:
            score += 0.5
        
        # Check lesson content for career indicators
        if content.get("lists"):
            career_lesson_count = 0
            total_lessons = 0
            
            for list_item in content["lists"]:
                for item in list_item.get("items", []):
                    total_lessons += 1
                    item_text = item.lower()
                    
                    # Count career-related lessons
                    if any(keyword in item_text for keyword in self.career_keywords.get("job_search", [])):
                        career_lesson_count += 1
                    elif any(keyword in item_text for keyword in self.career_keywords.get("professional_development", [])):
                        career_lesson_count += 1
            
            # If majority of lessons are career-related, boost score
            if total_lessons > 0 and career_lesson_count / total_lessons > 0.7:
                score += 0.6
        
        return min(score, 1.0)
    
    def find_keywords(self, title: str, content: Dict, keyword_dict: Dict) -> Dict:
        """Find keywords in title and content"""
        found_keywords = {}
        
        title_lower = title.lower()
        
        for category, keywords in keyword_dict.items():
            found_keywords[category] = []
            
            for keyword in keywords:
                if keyword in title_lower:
                    found_keywords[category].append({
                        "keyword": keyword,
                        "location": "title"
                    })
                
                # Check content
                if content.get("headers"):
                    for header in content["headers"]:
                        header_text = header.get("text", "").lower()
                        if keyword in header_text:
                            found_keywords[category].append({
                                "keyword": keyword,
                                "location": "header"
                            })
                
                if content.get("lists"):
                    for list_item in content["lists"]:
                        for item in list_item.get("items", []):
                            item_text = item.lower()
                            if keyword in item_text:
                                found_keywords[category].append({
                                    "keyword": keyword,
                                    "location": "content"
                                })
        
        return found_keywords
    
    def check_se_code_match(self, title: str) -> Dict:
        """Check if title contains software engineering course codes"""
        se_pattern = r"SE(\d{3})"
        matches = re.findall(se_pattern, title.upper())
        
        if matches:
            se_code = f"SE{matches[0]}"
            for level, codes in self.software_course_patterns.items():
                if se_code in codes:
                    return {
                        "matched": True,
                        "code": se_code,
                        "level": level,
                        "confidence": 0.8
                    }
        
        return {"matched": False, "code": None, "level": None, "confidence": 0.0}
    
    def analyze_content_indicators(self, content: Dict) -> Dict:
        """Analyze content for technical vs career indicators"""
        indicators = {
            "technical_indicators": [],
            "career_indicators": [],
            "lesson_topics": []
        }
        
        # Analyze lesson topics
        if content.get("lists"):
            for list_item in content["lists"]:
                for item in list_item.get("items", []):
                    lesson_topic = item.lower()
                    indicators["lesson_topics"].append(lesson_topic)
                    
                    # Technical indicators
                    if any(keyword in lesson_topic for keyword in self.technical_keywords.get("programming", [])):
                        indicators["technical_indicators"].append(lesson_topic)
                    
                    # Career indicators
                    if any(keyword in lesson_topic for keyword in self.career_keywords.get("job_search", [])):
                        indicators["career_indicators"].append(lesson_topic)
        
        return indicators
    
    def classify_all_courses(self, courses_data: List[Dict]) -> Dict:
        """Classify all courses in the dataset"""
        try:
            print("💻 SOFTWARE COURSE CLASSIFICATION")
            print("=" * 50)
            
            results = {
                "total_courses_analyzed": len(courses_data),
                "software_courses": [],
                "career_courses": [],
                "uncertain_courses": [],
                "classification_confidence": {},
                "analysis_timestamp": datetime.now().isoformat()
            }
            
            for i, course in enumerate(courses_data, 1):
                print(f"\n📚 Course {i}/{len(courses_data)}: {course.get('title', 'Unknown')[:50]}...")
                
                classification, confidence, analysis = self.classify_course(course)
                
                classified_course = {
                    "original_course": course,
                    "classification": classification,
                    "confidence": confidence,
                    "analysis": analysis,
                    "classification_timestamp": datetime.now().isoformat()
                }
                
                # Add to appropriate category
                if classification == "software":
                    results["software_courses"].append(classified_course)
                    print(f"   💻 SOFTWARE ({confidence:.2f} confidence)")
                elif classification == "career":
                    results["career_courses"].append(classified_course)
                    print(f"   💼 CAREER ({confidence:.2f} confidence)")
                else:
                    results["uncertain_courses"].append(classified_course)
                    print(f"   ❓ UNCERTAIN ({confidence:.2f} confidence)")
                
                # Show key indicators
                if analysis.get("se_code_match", {}).get("matched"):
                    se_code = analysis["se_code_match"]["code"]
                    level = analysis["se_code_match"]["level"]
                    print(f"   🎯 SE Code: {se_code} ({level})")
                
                technical_keywords = sum(len(keywords) for keywords in analysis.get("technical_keywords_found", {}).values())
                career_keywords = sum(len(keywords) for keywords in analysis.get("career_keywords_found", {}).values())
                
                if technical_keywords > 0:
                    print(f"   🔧 Technical keywords: {technical_keywords}")
                if career_keywords > 0:
                    print(f"   💼 Career keywords: {career_keywords}")
            
            # Calculate overall confidence
            total_classified = len(results["software_courses"]) + len(results["career_courses"])
            if total_classified > 0:
                avg_confidence = sum(
                    course["confidence"] for course in results["software_courses"] + results["career_courses"]
                ) / total_classified
                results["classification_confidence"]["average"] = avg_confidence
            
            # Store results
            self.classification_results = results
            
            # Print summary
            self.print_classification_summary()
            
            return results
            
        except Exception as e:
            print(f"❌ Classification error: {e}")
            return {"error": str(e)}
    
    def print_classification_summary(self):
        """Print classification summary"""
        results = self.classification_results
        
        print(f"\n📊 CLASSIFICATION SUMMARY")
        print("=" * 40)
        print(f"📚 Total courses analyzed: {results['total_courses_analyzed']}")
        print(f"💻 Software courses: {len(results['software_courses'])}")
        print(f"💼 Career courses: {len(results['career_courses'])}")
        print(f"❓ Uncertain courses: {len(results['uncertain_courses'])}")
        
        if results["classification_confidence"].get("average"):
            avg_conf = results["classification_confidence"]["average"]
            print(f"🎯 Average confidence: {avg_conf:.2f}")
        
        print(f"\n💻 SOFTWARE COURSES:")
        for i, course in enumerate(results["software_courses"][:5], 1):
            title = course["original_course"].get("title", "Unknown")[:40]
            confidence = course["confidence"]
            se_code = course["analysis"].get("se_code_match", {}).get("code", "N/A")
            print(f"   {i}. {title}... ({confidence:.2f}, {se_code})")
        
        if len(results["software_courses"]) > 5:
            print(f"   ... und {len(results['software_courses']) - 5} weitere")
        
        print(f"\n💼 CAREER COURSES:")
        for i, course in enumerate(results["career_courses"][:5], 1):
            title = course["original_course"].get("title", "Unknown")[:40]
            confidence = course["confidence"]
            print(f"   {i}. {title}... ({confidence:.2f})")
        
        if len(results["career_courses"]) > 5:
            print(f"   ... und {len(results['career_courses']) - 5} weitere")
    
    def save_classification_results(self):
        """Save classification results"""
        try:
            filename = f"software_course_classification_{self.session_id}.json"
            filepath = self.workspace_path / filename
            
            with open(filepath, 'w') as f:
                json.dump(self.classification_results, f, indent=2)
            
            print(f"\n💾 Classification results saved: {filename}")
            return str(filepath)
            
        except Exception as e:
            print(f"❌ Save results error: {e}")
            return None
    
    def load_and_classify_existing_data(self):
        """Load existing course data and classify"""
        try:
            # Try to load course processing data
            proc_files = list(self.workspace_path.glob("course_processing_*.json"))
            if not proc_files:
                print("❌ No course processing data found")
                return False
            
            latest_file = max(proc_files, key=lambda x: x.stat().st_mtime)
            print(f"📁 Loading data from: {latest_file.name}")
            
            with open(latest_file, 'r') as f:
                proc_data = json.load(f)
            
            # Extract courses
            courses = proc_data.get("processing_state", {}).get("courses_loaded", [])
            if not courses:
                print("❌ No courses found in processing data")
                return False
            
            print(f"📚 Found {len(courses)} courses to classify")
            
            # Classify all courses
            results = self.classify_all_courses(courses)
            
            # Save results
            self.save_classification_results()
            
            return True
            
        except Exception as e:
            print(f"❌ Load and classify error: {e}")
            return False

def main():
    """Main execution"""
    classifier = SoftwareCourseClassifier()
    classifier.load_and_classify_existing_data()

if __name__ == "__main__":
    main()
