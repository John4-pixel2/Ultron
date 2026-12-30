#!/usr/bin/env python3
"""
Master Documentation Somalier Agent - AQUAL Wise Integration.

Specialized agent for documentation intelligence, knowledge management,
and system documentation within the AQUAL framework.
"""

import asyncio
import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional


class DocumentationType(Enum):
    """Types of documentation."""

    API_DOCS = "api_docs"
    SYSTEM_DOCS = "system_docs"
    USER_GUIDES = "user_guides"
    KNOWLEDGE_BASE = "knowledge_base"
    PATTERN_DOCS = "pattern_docs"
    PROJECT_DOCS = "project_docs"
    TECHNICAL_DOCS = "technical_docs"
    BUSINESS_DOCS = "business_docs"


class DocumentationComplexity(Enum):
    """Documentation complexity levels."""

    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"
    COMPREHENSIVE = "comprehensive"


@dataclass
class DocumentationRequest:
    """Represents a documentation request."""

    request_id: str
    user_request: str
    doc_type: DocumentationType
    complexity: DocumentationComplexity
    context: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    status: str = "pending"


@dataclass
class DocumentationResponse:
    """Represents documentation response."""

    request_id: str
    documentation: str
    metadata: Dict[str, Any]
    related_patterns: List[str]
    action_items: List[Dict[str, Any]]
    confidence: float
    generated_at: datetime = field(default_factory=datetime.now)


class DocumentationSomalier:
    # TODO: Split into smaller, focused classes
    # TODO: Extract related methods into separate modules
    # TODO: Use composition over inheritance
    """Master Documentation Somalier Agent."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.knowledge_base = (
            project_root / ".mission_data" / "documentation_knowledge.json"
        )
        self.patterns_db = (
            project_root / ".mission_data" / "documentation_patterns.json"
        )

        self._initialize_documentation_system()

    def _initialize_documentation_system(self):
        # TODO: Separate pure logic from side effects
        # TODO: Create pure function for logic
        # TODO: Create side effect handler
        """Initialize documentation system."""
        self.knowledge_base.parent.mkdir(exist_ok=True)
        self.patterns_db.parent.mkdir(exist_ok=True)

        if not self.knowledge_base.exists():
            initial_knowledge = {
                "documentation_entries": {},
                "api_endpoints": {},
                "system_patterns": {},
                "user_guides": {},
                "created_at": datetime.now().isoformat(),
            }
            with open(self.knowledge_base, "w") as f:
                json.dump(initial_knowledge, f, indent=2)

        if not self.patterns_db.exists():
            initial_patterns = {
                "documentation_patterns": {
                    "api_docs": {
                        "endpoint_structure": {
                            "template": "### {endpoint_name}\n\n**Method**: {method}\n**URL**: {url}\n**Description**: {description}\n**Parameters**:\n{parameters}\n**Response**:\n{response}\n**Example**:\n```json\n{example}\n```",
                            "sections": [
                                "endpoint_name",
                                "method",
                                "url",
                                "description",
                                "parameters",
                                "response",
                                "example",
                            ],
                        },
                        "authentication": {
                            "template": "## Authentication\n\n{auth_type} authentication required.\n\n**Headers**:\n```json\n{headers}\n```\n\n**Token Format**: {token_format}",
                            "sections": ["auth_type", "headers", "token_format"],
                        },
                    },
                    "system_docs": {
                        "architecture": {
                            "template": "# System Architecture\n\n## Overview\n{overview}\n\n## Components\n{components}\n\n## Data Flow\n{data_flow}\n\n## Security\n{security}",
                            "sections": [
                                "overview",
                                "components",
                                "data_flow",
                                "security",
                            ],
                        },
                        "deployment": {
                            "template": "# Deployment Guide\n\n## Prerequisites\n{prerequisites}\n\n## Installation\n{installation}\n\n## Configuration\n{configuration}\n\n## Monitoring\n{monitoring}",
                            "sections": [
                                "prerequisites",
                                "installation",
                                "configuration",
                                "monitoring",
                            ],
                        },
                    },
                    "user_guides": {
                        "getting_started": {
                            "template": "# Getting Started\n\n## Welcome\n{welcome}\n\n## Quick Start\n{quick_start}\n\n## Basic Usage\n{basic_usage}\n\n## Common Tasks\n{common_tasks}",
                            "sections": [
                                "welcome",
                                "quick_start",
                                "basic_usage",
                                "common_tasks",
                            ],
                        },
                        "troubleshooting": {
                            "template": "# Troubleshooting\n\n## Common Issues\n{common_issues}\n\n## Solutions\n{solutions}\n\n## Support\n{support}",
                            "sections": ["common_issues", "solutions", "support"],
                        },
                    },
                },
                "created_at": datetime.now().isoformat(),
            }
            with open(self.patterns_db, "w") as f:
                json.dump(initial_patterns, f, indent=2)

    def analyze_documentation_request(self, user_request: str) -> DocumentationRequest:
        # TODO: Separate pure logic from side effects
        # TODO: Create pure function for logic
        # TODO: Create side effect handler
        """Analyze user request and create documentation request."""
        request_lower = user_request.lower()

        # Determine documentation type
        doc_type_keywords = {
            DocumentationType.API_DOCS: [
                "api",
                "endpoint",
                "rest",
                "graphql",
                "interface",
            ],
            DocumentationType.SYSTEM_DOCS: [
                "system",
                "architecture",
                "deployment",
                "infrastructure",
            ],
            DocumentationType.USER_GUIDES: [
                "guide",
                "tutorial",
                "how to",
                "getting started",
                "user",
            ],
            DocumentationType.KNOWLEDGE_BASE: [
                "knowledge",
                "wiki",
                "documentation",
                "docs",
            ],
            DocumentationType.PATTERN_DOCS: [
                "pattern",
                "template",
                "framework",
                "design",
            ],
            DocumentationType.PROJECT_DOCS: ["project", "overview", "summary", "scope"],
            DocumentationType.TECHNICAL_DOCS: [
                "technical",
                "implementation",
                "code",
                "development",
            ],
            DocumentationType.BUSINESS_DOCS: [
                "business",
                "requirements",
                "specification",
                "analysis",
            ],
        }

        doc_type = DocumentationType.KNOWLEDGE_BASE  # default
        for d_type, keywords in doc_type_keywords.items():
            if any(keyword in request_lower for keyword in keywords):
                doc_type = d_type
                break

        # Determine complexity
        complexity_keywords = {
            DocumentationComplexity.SIMPLE: ["simple", "basic", "quick", "overview"],
            DocumentationComplexity.MODERATE: [
                "detailed",
                "comprehensive",
                "complete",
                "full",
            ],
            DocumentationComplexity.COMPLEX: ["advanced", "expert", "deep", "thorough"],
            DocumentationComplexity.COMPREHENSIVE: [
                "everything",
                "all",
                "complete system",
                "full documentation",
            ],
        }

        complexity = DocumentationComplexity.MODERATE  # default
        for comp_level, keywords in complexity_keywords.items():
            if any(keyword in request_lower for keyword in keywords):
                complexity = comp_level
                break

        return DocumentationRequest(
            request_id=str(uuid.uuid4()),
            user_request=user_request,
            doc_type=doc_type,
            complexity=complexity,
        )

    async def generate_documentation(
        self, request: DocumentationRequest
    ) -> DocumentationResponse:
        """Generate documentation based on request."""
        # Load patterns
        with open(self.patterns_db, "r") as f:
            patterns = json.load(f)

        # Select appropriate pattern
        pattern_key = f"{request.doc_type.value}_docs"
        available_patterns = patterns["documentation_patterns"].get(pattern_key, {})

        # Generate documentation based on type
        if request.doc_type == DocumentationType.API_DOCS:
            documentation = await self._generate_api_docs(request, available_patterns)
        elif request.doc_type == DocumentationType.SYSTEM_DOCS:
            documentation = await self._generate_system_docs(
                request, available_patterns
            )
        elif request.doc_type == DocumentationType.USER_GUIDES:
            documentation = await self._generate_user_guides(
                request, available_patterns
            )
        else:
            documentation = await self._generate_general_docs(
                request, available_patterns
            )

        # Extract related patterns
        related_patterns = list(available_patterns.keys())

        # Generate action items
        action_items = self._generate_documentation_actions(request, documentation)

        # Calculate confidence
        confidence = self._calculate_documentation_confidence(request, documentation)

        return DocumentationResponse(
            request_id=request.request_id,
            documentation=documentation,
            metadata={
                "doc_type": request.doc_type.value,
                "complexity": request.complexity.value,
                "pattern_used": pattern_key,
                "sections_count": documentation.count("\n##"),
                "word_count": len(documentation.split()),
            },
            related_patterns=related_patterns,
            action_items=action_items,
            confidence=confidence,
        )

    async def _generate_api_docs(
        self, request: DocumentationRequest, patterns: Dict[str, Any]
    ) -> str:
        """Generate API documentation."""
        doc_content = (
            f"# API Documentation\n\nGenerated for: {request.user_request}\n\n"
        )

        # API Overview
        doc_content += "## API Overview\n\n"
        doc_content += (
            "This API provides secure access to banking operations and AI services.\n\n"
        )

        # Authentication
        if "authentication" in patterns:
            auth_pattern = patterns["authentication"]
            doc_content += auth_pattern["template"].format(
                auth_type="JWT Bearer Token",
                headers='{\n  "Authorization": "Bearer <token>",\n  "Content-Type": "application/json"\n}',
                token_format="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
            )
            doc_content += "\n\n"

        # Endpoints
        doc_content += "## Endpoints\n\n"

        # Master Somalier endpoints
        doc_content += "### Master Somalier System\n\n"
        endpoints = [
            {
                "name": "Process User Request",
                "method": "POST",
                "url": "/api/somalier/request",
                "description": "Submit natural language request to AI swarm",
                "parameters": '{\n  "user_request": "string",\n  "user_role": "string"\n}',
                "response": '{\n  "response": "string",\n  "confidence": "number",\n  "contributing_agents": ["string"]\n}',
                "example": '{\n  "user_request": "I need a secure payment system",\n  "user_role": "developer"\n}',
            },
            {
                "name": "Get System Status",
                "method": "GET",
                "url": "/api/somalier/status",
                "description": "Get current system status and agent availability",
                "parameters": "None",
                "response": '{\n  "total_agents": "number",\n  "available_agents": "number",\n  "system_health": "string"\n}',
                "example": "N/A",
            },
        ]

        for endpoint in endpoints:
            doc_content += f"#### {endpoint['name']}\n\n"
            doc_content += f"**Method**: {endpoint['method']}\n"
            doc_content += f"**URL**: {endpoint['url']}\n"
            doc_content += f"**Description**: {endpoint['description']}\n\n"
            doc_content += (
                f"**Parameters**:\n```json\n{endpoint['parameters']}\n```\n\n"
            )
            doc_content += f"**Response**:\n```json\n{endpoint['response']}\n```\n\n"
            doc_content += f"**Example**:\n```json\n{endpoint['example']}\n```\n\n"

        # File Upload endpoints
        doc_content += "### File Upload System\n\n"
        upload_endpoints = [
            {
                "name": "Upload File",
                "method": "POST",
                "url": "/api/upload/file",
                "description": "Upload file for AI analysis",
                "parameters": '{\n  "file": "multipart/form-data",\n  "user_id": "string"\n}',
                "response": '{\n  "file_id": "string",\n  "upload_status": "string",\n  "file_info": "object"\n}',
                "example": 'curl -X POST -F "file=@document.pdf" http://localhost:8000/api/upload/file',
            },
            {
                "name": "Analyze File",
                "method": "POST",
                "url": "/api/upload/analyze",
                "description": "Analyze uploaded file with AI",
                "parameters": '{\n  "file_id": "string",\n  "analysis_type": "string"\n}',
                "response": '{\n  "analysis": "object",\n  "confidence": "number",\n  "recommendations": ["string"]\n}',
                "example": '{\n  "file_id": "20260303_184223_document.pdf",\n  "analysis_type": "comprehensive"\n}',
            },
        ]

        for endpoint in upload_endpoints:
            doc_content += f"#### {endpoint['name']}\n\n"
            doc_content += f"**Method**: {endpoint['method']}\n"
            doc_content += f"**URL**: {endpoint['url']}\n"
            doc_content += f"**Description**: {endpoint['description']}\n\n"
            doc_content += (
                f"**Parameters**:\n```json\n{endpoint['parameters']}\n```\n\n"
            )
            doc_content += f"**Response**:\n```json\n{endpoint['response']}\n```\n\n"
            doc_content += f"**Example**:\n```json\n{endpoint['example']}\n```\n\n"

        return doc_content

    async def _generate_system_docs(
        self, request: DocumentationRequest, patterns: Dict[str, Any]
    ) -> str:
        """Generate system documentation."""
        doc_content = (
            f"# System Documentation\n\nGenerated for: {request.user_request}\n\n"
        )

        # Architecture Overview
        doc_content += "## System Architecture\n\n"
        doc_content += "### Overview\n\n"
        doc_content += "The AQUAL (AI Quality Assurance & Learning) framework is a multi-layer agentic system designed for intelligent automation and decision-making.\n\n"

        doc_content += "### Components\n\n"
        components = [
            {
                "name": "Master Somalier System",
                "description": "Central orchestration layer with natural language interface",
                "capabilities": [
                    "Swarm intelligence",
                    "Multi-agent coordination",
                    "Natural language processing",
                ],
            },
            {
                "name": "Specialized Agents",
                "description": "Domain-specific AI agents with expertise areas",
                "capabilities": [
                    "Code generation",
                    "Security analysis",
                    "Business intelligence",
                    "Data analysis",
                    "System architecture",
                ],
            },
            {
                "name": "Mocking University",
                "description": "Learning and experimentation system for continuous improvement",
                "capabilities": [
                    "Pattern recognition",
                    "Knowledge base management",
                    "Performance tracking",
                ],
            },
            {
                "name": "File Upload & Harvester System",
                "description": "Document intelligence and metadata analysis",
                "capabilities": [
                    "Secure file handling",
                    "Hash-based intelligence",
                    "Pattern matching",
                ],
            },
            {
                "name": "Banking Authentication Framework",
                "description": "Role-based access control and security",
                "capabilities": [
                    "JWT authentication",
                    "Role management",
                    "Microservices integration",
                ],
            },
        ]

        for component in components:
            doc_content += f"#### {component['name']}\n\n"
            doc_content += f"**Description**: {component['description']}\n\n"
            doc_content += f"**Capabilities**:\n"
            for capability in component["capabilities"]:
                doc_content += f"- {capability}\n"
            doc_content += "\n"

        # Data Flow
        doc_content += "### Data Flow\n\n"
        doc_content += (
            "1. **User Request** → Master Somalier (Natural Language Processing)\n"
        )
        doc_content += "2. **Task Analysis** → Agent Selection (Capability Matching)\n"
        doc_content += "3. **Swarm Processing** → Multi-Agent Collaboration\n"
        doc_content += "4. **Response Synthesis** → Manager-Ready Output\n"
        doc_content += "5. **Learning** → Mocking University (Pattern Storage)\n\n"

        # Security
        doc_content += "### Security\n\n"
        doc_content += "- **Authentication**: JWT-based role management\n"
        doc_content += "- **Authorization**: Service-level access control\n"
        doc_content += "- **Data Protection**: Encrypted storage and transmission\n"
        doc_content += "- **Audit Logging**: Complete access tracking\n"
        doc_content += "- **Compliance**: Banking-grade security standards\n\n"

        return doc_content

    async def _generate_user_guides(
        self, request: DocumentationRequest, patterns: Dict[str, Any]
    ) -> str:
        """Generate user guides."""
        doc_content = f"# User Guide\n\nGenerated for: {request.user_request}\n\n"

        # Getting Started
        doc_content += "## Getting Started\n\n"
        doc_content += "### Welcome\n\n"
        doc_content += "Welcome to the Master Somalier System - your personal AI assistant with swarm intelligence. This guide will help you get started with natural language task processing.\n\n"

        doc_content += "### Quick Start\n\n"
        doc_content += "1. **Start the System**:\n```bash\npython3 master_somalier_system.py\n```\n\n"
        doc_content += "2. **Make Your First Request**:\n```\n🎯 You: I need a secure payment system\n🤖 Swarm: Processing with security_guardian and system_architect agents...\n```\n\n"
        doc_content += "3. **Review Results**:\n```\n🎯 Response (94% Confidence):\n## Multi-Agent Analysis...\n[Detailed analysis with action items]\n```\n\n"

        # Basic Usage
        doc_content += "### Basic Usage\n\n"
        doc_content += "#### For Managers\n\n"
        doc_content += '**Example Requests**:\n- "I need a dashboard for team performance metrics"\n- "Create a market analysis report for Q4"\n- "Analyze our business strategy"\n\n'

        doc_content += "#### For Developers\n\n"
        doc_content += '**Example Requests**:\n- "Implement a secure API with authentication"\n- "Optimize our database performance"\n- "Create a microservices architecture"\n\n'

        doc_content += "#### For Security Analysts\n\n"
        doc_content += '**Example Requests**:\n- "Analyze security vulnerabilities in our system"\n- "Review our compliance status"\n- "Implement security best practices"\n\n'

        # Common Tasks
        doc_content += "### Common Tasks\n\n"
        doc_content += "#### File Analysis\n\n"
        doc_content += "1. Upload files through the file upload system\n"
        doc_content += '2. Request AI analysis: "Analyze the uploaded PDF document"\n'
        doc_content += "3. Review insights and recommendations\n\n"

        doc_content += "#### System Status\n\n"
        doc_content += "Type 'status' in the CLI to see:\n"
        doc_content += "- Available agents\n"
        doc_content += "- System health\n"
        doc_content += "- Recent activity\n\n"

        return doc_content

    async def _generate_general_docs(
        self, request: DocumentationRequest, patterns: Dict[str, Any]
    ) -> str:
        """Generate general documentation."""
        doc_content = f"# Documentation\n\nGenerated for: {request.user_request}\n\n"

        doc_content += "## Overview\n\n"
        doc_content += "This documentation covers the AQUAL framework and its components. The system is designed to provide intelligent automation through swarm intelligence.\n\n"

        doc_content += "## Key Features\n\n"
        doc_content += (
            "- **Natural Language Interface**: Tell the system what you want\n"
        )
        doc_content += (
            "- **Swarm Intelligence**: Multiple agents collaborate on solutions\n"
        )
        doc_content += (
            "- **Role-Based Responses**: Tailored answers for different user types\n"
        )
        doc_content += (
            "- **Learning System**: Improves over time through Mocking University\n"
        )
        doc_content += (
            "- **Banking-Grade Security**: Enterprise-level security and compliance\n\n"
        )

        return doc_content

    def _generate_documentation_actions(
        self, request: DocumentationRequest, documentation: str
    ) -> List[Dict[str, Any]]:
        """Generate action items for documentation."""
        actions = []

        if request.doc_type == DocumentationType.API_DOCS:
            actions.extend(
                [
                    {"action": "Review API endpoints for accuracy", "priority": "high"},
                    {"action": "Test authentication examples", "priority": "high"},
                    {"action": "Update response schemas", "priority": "medium"},
                ]
            )
        elif request.doc_type == DocumentationType.SYSTEM_DOCS:
            actions.extend(
                [
                    {"action": "Validate architecture diagrams", "priority": "medium"},
                    {"action": "Update security documentation", "priority": "high"},
                    {"action": "Add deployment instructions", "priority": "medium"},
                ]
            )
        elif request.doc_type == DocumentationType.USER_GUIDES:
            actions.extend(
                [
                    {"action": "Test quick start instructions", "priority": "high"},
                    {"action": "Add more examples", "priority": "medium"},
                    {"action": "Create video tutorials", "priority": "low"},
                ]
            )

        return actions

    def _calculate_documentation_confidence(
        self, request: DocumentationRequest, documentation: str
    ) -> float:
        # TODO: Separate pure logic from side effects
        # TODO: Create pure function for logic
        # TODO: Create side effect handler
        """Calculate confidence in documentation."""
        base_confidence = 0.8

        # Length bonus
        length_bonus = min(len(documentation) / 1000, 0.1)

        # Structure bonus
        structure_bonus = min(documentation.count("\n##") / 10, 0.1)

        total_confidence = base_confidence + length_bonus + structure_bonus
        return min(total_confidence, 1.0)

    async def process_documentation_request(
        self, user_request: str
    ) -> DocumentationResponse:
        """Process documentation request end-to-end."""
        # Analyze request
        request = self.analyze_documentation_request(user_request)

        # Generate documentation
        response = await self.generate_documentation(request)

        # Store in knowledge base
        await self._store_documentation(request, response)

        return response

    async def _store_documentation(
        self, request: DocumentationRequest, response: DocumentationResponse
    ):
        """Store documentation in knowledge base."""
        with open(self.knowledge_base, "r") as f:
            knowledge = json.load(f)

        # Store documentation entry
        knowledge["documentation_entries"][request.request_id] = {
            "user_request": request.user_request,
            "doc_type": request.doc_type.value,
            "complexity": request.complexity.value,
            "documentation": response.documentation,
            "metadata": response.metadata,
            "confidence": response.confidence,
            "created_at": datetime.now().isoformat(),
        }

        with open(self.knowledge_base, "w") as f:
            json.dump(knowledge, f, indent=2)


# CLI Interface
async def documentation_somalier_cli():
    """Command line interface for Documentation Somalier."""
    somalier = DocumentationSomalier(Path("."))

    print("📚 Master Documentation Somalier Agent")
    print("=" * 50)
    print("Tell me what documentation you need.")
    print("Type 'quit' to exit.")
    print()

    while True:
        try:
            user_input = input("📝 You: ").strip()

            if user_input.lower() == "quit":
                print("👋 Goodbye!")
                break

            if not user_input:
                continue

            # Process request
            print("\n📚 Generating documentation...")
            response = await somalier.process_documentation_request(user_input)

            print(f"\n📝 Documentation (Confidence: {response.confidence:.1%})")
            print("-" * 50)
            print(response.documentation)

            if response.action_items:
                print(f"\n📋 Action Items:")
                for item in response.action_items:
                    print(f"• {item['action']} ({item['priority']} priority)")

            print(f"\n📊 Metadata: {response.metadata}")
            print("=" * 50)

        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


if __name__ == "__main__":
    asyncio.run(documentation_somalier_cli())
