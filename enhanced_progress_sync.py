#!/usr/bin/env python3
"""
Enhanced Masterschool Progress Sync
Integrates scraped course data with dashboard visualization
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

class EnhancedProgressSync:
    """Enhanced sync system that integrates scraped course data"""
    
    def __init__(self):
        self.scraped_data_file = "scraped_courses_auto.json"
        self.output_file = "enhanced_masterschool_progress.json"
        self.masterschool_progress_file = "masterschool_progress.json"
        
    def load_scraped_course_data(self) -> List[Dict]:
        """Load course data from the scraper"""
        try:
            with open(self.scraped_data_file, 'r') as f:
                data = json.load(f)
                print(f"Loaded {len(data)} courses from scraper data")
                return data
        except FileNotFoundError:
            print(f"Scraper data file {self.scraped_data_file} not found")
            return []
        except json.JSONDecodeError as e:
            print(f"Error parsing scraper data: {e}")
            return []
    
    def load_masterschool_progress(self) -> Dict:
        """Load existing Masterschool progress data"""
        try:
            with open(self.masterschool_progress_file, 'r') as f:
                data = json.load(f)
                print(f"Loaded existing Masterschool progress data")
                return data
        except FileNotFoundError:
            print(f"Masterschool progress file {self.masterschool_progress_file} not found")
            return {}
        except json.JSONDecodeError as e:
            print(f"Error parsing Masterschool progress: {e}")
            return {}
    
    def create_enhanced_course_catalog(self, scraped_courses: List[Dict]) -> Dict:
        """Create enhanced course catalog from scraped data"""
        
        course_catalog = {}
        
        for course in scraped_courses:
            course_code = course["course_code"]
            
            # Create comprehensive course entry
            course_catalog[course_code] = {
                "name": course["course_name"],
                "code": course_code,
                "progress_percentage": course["progress_percentage"],
                "completed_units": course["completed_units"],
                "total_units": course["total_units"],
                "status": course["status"],
                "difficulty": course["difficulty"],
                "estimated_hours": course["estimated_hours"],
                "course_url": course["course_url"],
                "last_accessed": course.get("last_accessed"),
                "skills_gained": course["skills_gained"],
                "prerequisites": course["prerequisites"],
                "career_paths": course["career_paths"],
                "requirements": course["requirements"],
                "units": course["units"],
                "quiz_results": course["quiz_results"],
                "scraped_at": course["scraped_at"],
                "data_source": course["data_source"],
                "scraper_version": course["scraper_version"]
            }
        
        return course_catalog
    
    def calculate_overall_metrics(self, course_catalog: Dict) -> Dict:
        """Calculate overall learning metrics"""
        
        total_courses = len(course_catalog)
        completed_courses = len([c for c in course_catalog.values() if c["status"] == "completed"])
        in_progress_courses = len([c for c in course_catalog.values() if c["status"] == "in_progress"])
        pending_courses = len([c for c in course_catalog.values() if c["status"] == "pending"])
        
        total_units = sum(c["total_units"] for c in course_catalog.values())
        completed_units = sum(c["completed_units"] for c in course_catalog.values())
        
        overall_progress = (completed_units / total_units * 100) if total_units > 0 else 0
        
        # Calculate estimated hours
        total_estimated_hours = sum(c["estimated_hours"] for c in course_catalog.values())
        completed_hours = 0
        for course in course_catalog.values():
            course_progress = course["progress_percentage"] / 100
            completed_hours += course["estimated_hours"] * course_progress
        
        # Calculate skills and career paths
        all_skills = []
        all_career_paths = []
        
        for course in course_catalog.values():
            all_skills.extend(course["skills_gained"])
            all_career_paths.extend(course["career_paths"])
        
        unique_skills = list(set(all_skills))
        unique_career_paths = list(set(all_career_paths))
        
        metrics = {
            "total_courses": total_courses,
            "completed_courses": completed_courses,
            "in_progress_courses": in_progress_courses,
            "pending_courses": pending_courses,
            "total_units": total_units,
            "completed_units": completed_units,
            "overall_progress_percentage": round(overall_progress, 1),
            "total_estimated_hours": total_estimated_hours,
            "completed_hours": round(completed_hours, 1),
            "remaining_hours": round(total_estimated_hours - completed_hours, 1),
            "unique_skills_gained": len(unique_skills),
            "unique_career_paths": len(unique_career_paths),
            "all_skills": unique_skills,
            "all_career_paths": unique_career_paths
        }
        
        return metrics
    
    def create_learning_insights(self, course_catalog: Dict, existing_progress: Dict) -> Dict:
        """Create comprehensive learning insights"""
        
        # Base insights from existing progress if available
        base_insights = existing_progress.get("learning_insights", {
            "trust_score": 85,
            "accuracy": 90,
            "response_time": 0.5,
            "patterns_learned": 50,
            "content_categories": 10,
            "knowledge_domains": []
        })
        
        # Enhanced insights based on scraped data
        completed_courses = [c for c in course_catalog.values() if c["status"] == "completed"]
        in_progress_courses = [c for c in course_catalog.values() if c["status"] == "in_progress"]
        
        # Calculate trust score based on course completion
        completion_rate = len(completed_courses) / len(course_catalog) if course_catalog else 0
        trust_score = base_insights["trust_score"] + (completion_rate * 10)
        trust_score = min(99, trust_score)  # Cap at 99
        
        # Calculate accuracy based on quiz results
        all_quiz_scores = []
        for course in course_catalog.values():
            for quiz in course["quiz_results"]:
                all_quiz_scores.append(quiz["score"])
        
        quiz_accuracy = sum(all_quiz_scores) / len(all_quiz_scores) if all_quiz_scores else base_insights["accuracy"]
        accuracy = (base_insights["accuracy"] + quiz_accuracy) / 2
        
        # Knowledge domains from all courses
        knowledge_domains = []
        for course in course_catalog.values():
            if course["code"] == "SE101":
                knowledge_domains.extend(["tech_foundations", "programming", "software_engineering"])
            elif course["code"] == "DS101":
                knowledge_domains.extend(["data_science", "statistics", "machine_learning", "python"])
            elif course["code"] == "WD101":
                knowledge_domains.extend(["web_development", "html_css", "javascript", "frontend"])
            elif course["code"] == "BA101":
                knowledge_domains.extend(["business_analytics", "data_analysis", "reporting"])
        
        knowledge_domains = list(set(knowledge_domains))
        
        # Content categories based on skills
        content_categories = len(set([
            skill.split()[0].lower() for course in course_catalog.values() 
            for skill in course["skills_gained"]
        ]))
        
        # Patterns learned based on units completed
        total_units_completed = sum(c["completed_units"] for c in course_catalog.values())
        patterns_learned = base_insights["patterns_learned"] + (total_units_completed * 2)
        
        # Response time improves with more courses completed
        response_time = base_insights["response_time"] * (1 - (len(completed_courses) * 0.1))
        response_time = max(0.1, response_time)  # Minimum response time
        
        enhanced_insights = {
            "trust_score": round(trust_score, 1),
            "accuracy": round(accuracy, 1),
            "response_time": round(response_time, 2),
            "patterns_learned": patterns_learned,
            "content_categories": content_categories,
            "knowledge_domains": knowledge_domains,
            "completed_courses_count": len(completed_courses),
            "in_progress_courses_count": len(in_progress_courses),
            "total_quiz_attempts": len(all_quiz_scores),
            "average_quiz_score": round(quiz_accuracy, 1) if all_quiz_scores else 0,
            "strength_areas": [
                "Course completion consistency",
                "Quiz performance",
                "Multi-domain learning"
            ],
            "improvement_areas": [
                area for course in in_progress_courses 
                for area in course["requirements"]["pending_requirements"]
            ][:5]  # Top 5 improvement areas
        }
        
        return enhanced_insights
    
    def create_enhanced_progress_data(self) -> Dict:
        """Create comprehensive enhanced progress data"""
        
        print("## ENHANCED MASTERSCHOOL PROGRESS SYNC ##")
        print("=" * 60)
        print("Integrating scraped course data with existing progress")
        print("")
        
        # Load scraped course data
        scraped_courses = self.load_scraped_course_data()
        if not scraped_courses:
            print("No scraped course data found. Please run the scraper first.")
            return {}
        
        # Load existing progress data
        existing_progress = self.load_masterschool_progress()
        
        # Create enhanced course catalog
        course_catalog = self.create_enhanced_course_catalog(scraped_courses)
        
        # Calculate overall metrics
        metrics = self.calculate_overall_metrics(course_catalog)
        
        # Create learning insights
        learning_insights = self.create_learning_insights(course_catalog, existing_progress)
        
        # Build enhanced progress data
        enhanced_data = {
            "timestamp": datetime.now().isoformat(),
            "data_version": "enhanced_v1",
            "course_catalog": course_catalog,
            "metrics": metrics,
            "learning_insights": learning_insights,
            "integration_info": {
                "scraped_courses_count": len(scraped_courses),
                "data_source": "masterschool_course_scraper_auto",
                "integration_timestamp": datetime.now().isoformat(),
                "existing_data_merged": bool(existing_progress)
            }
        }
        
        # Merge with existing progress data if available
        if existing_progress:
            # Preserve some existing fields
            preserved_fields = [
                "automation_metrics",
                "system_learning",
                "predicted_success_rate",
                "estimated_completion_time"
            ]
            
            for field in preserved_fields:
                if field in existing_progress:
                    enhanced_data[field] = existing_progress[field]
        
        # Save enhanced data
        with open(self.output_file, 'w') as f:
            json.dump(enhanced_data, f, indent=2)
        
        print(f"Enhanced progress data saved to: {self.output_file}")
        
        return enhanced_data
    
    def create_dashboard_report(self, enhanced_data: Dict) -> None:
        """Create a comprehensive dashboard report"""
        
        if not enhanced_data:
            print("No enhanced data available for report")
            return
        
        metrics = enhanced_data["metrics"]
        course_catalog = enhanced_data["course_catalog"]
        learning_insights = enhanced_data["learning_insights"]
        
        print("\n## ENHANCED DASHBOARD REPORT ##")
        print("=" * 60)
        
        # Overall Summary
        print("### OVERALL LEARNING SUMMARY ###")
        print(f"Total Courses: {metrics['total_courses']}")
        print(f"Completed: {metrics['completed_courses']}")
        print(f"In Progress: {metrics['in_progress_courses']}")
        print(f"Pending: {metrics['pending_courses']}")
        print(f"Overall Progress: {metrics['overall_progress_percentage']}%")
        print(f"Total Units: {metrics['completed_units']}/{metrics['total_units']}")
        print(f"Learning Time: {metrics['completed_hours']}/{metrics['total_estimated_hours']} hours")
        print("")
        
        # Course Details
        print("### COURSE DETAILS ###")
        for course_code, course in course_catalog.items():
            status_icon = " " if course["status"] == "completed" else " " if course["status"] == "in_progress" else " "
            print(f"{status_icon} {course['name']}")
            print(f"    Progress: {course['progress_percentage']}% ({course['completed_units']}/{course['total_units']} units)")
            print(f"    Status: {course['status']}")
            print(f"    Difficulty: {course['difficulty']}")
            print(f"    Requirements: {course['requirements']['met_count']}/{course['requirements']['total_requirements']} met")
            print("")
        
        # Learning Insights
        print("### LEARNING INSIGHTS ###")
        print(f"Trust Score: {learning_insights['trust_score']}%")
        print(f"Accuracy: {learning_insights['accuracy']}%")
        print(f"Response Time: {learning_insights['response_time']}s")
        print(f"Patterns Learned: {learning_insights['patterns_learned']}")
        print(f"Knowledge Domains: {len(learning_insights['knowledge_domains'])}")
        print(f"Average Quiz Score: {learning_insights['average_quiz_score']}%")
        print("")
        
        # Skills & Career Paths
        print("### SKILLS & CAREER PATHS ###")
        print(f"Unique Skills Gained: {metrics['unique_skills_gained']}")
        print(f"Career Path Options: {metrics['unique_career_paths']}")
        print("")
        print("Top Skills:")
        for i, skill in enumerate(metrics['all_skills'][:10], 1):
            print(f"  {i}. {skill}")
        print("")
        print("Career Options:")
        for i, path in enumerate(metrics['all_career_paths'], 1):
            print(f"  {i}. {path}")
        print("")
        
        # Recommendations
        print("### RECOMMENDATIONS ###")
        
        # Find next course to focus on
        in_progress_courses = [c for c in course_catalog.values() if c["status"] == "in_progress"]
        if in_progress_courses:
            # Sort by progress (highest first)
            next_course = max(in_progress_courses, key=lambda x: x["progress_percentage"])
            print(f"1. Focus on completing: {next_course['name']} ({next_course['progress_percentage']}% complete)")
            print(f"   Only {next_course['total_units'] - next_course['completed_units']} units remaining")
        
        # Find pending courses with prerequisites met
        pending_courses = [c for c in course_catalog.values() if c["status"] == "pending"]
        completed_courses = [c for c in course_catalog.values() if c["status"] == "completed"]
        if pending_courses and completed_courses:
            print(f"2. Consider starting: {pending_courses[0]['name']}")
            print(f"   Prerequisites: {pending_courses[0]['prerequisites']}")
        
        print(f"3. Continue learning to improve Trust Score: {learning_insights['trust_score']}%")
        print(f"4. Focus on improvement areas: {', '.join(learning_insights['improvement_areas'][:3])}")
        
        print("\n" + "=" * 60)
        print("Enhanced dashboard integration complete!")
        print(f"Data available for dashboard: {self.output_file}")

def main():
    """Main execution function"""
    print("## ENHANCED MASTERSCHOOL PROGRESS SYNC ##")
    print("=" * 60)
    print("Integrating scraped course data with dashboard visualization")
    print("")
    
    sync = EnhancedProgressSync()
    
    # Create enhanced progress data
    enhanced_data = sync.create_enhanced_progress_data()
    
    if enhanced_data:
        # Create dashboard report
        sync.create_dashboard_report(enhanced_data)
        
        print(f"\n## INTEGRATION COMPLETE ##")
        print("1. Scraped course data integrated with existing progress")
        print("2. Enhanced learning insights generated")
        print("3. Dashboard-ready data structure created")
        print("4. Comprehensive report generated")
        print("")
        print("## NEXT STEPS ##")
        print("1. Update dashboard to use enhanced data structure")
        print("2. Add real-time course progress tracking")
        print("3. Implement course completion automation")
        print("4. Add career path recommendations")
    else:
        print("Enhanced progress sync failed. Please check scraper data.")

if __name__ == "__main__":
    main()
