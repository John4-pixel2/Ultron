#!/usr/bin/env python3
"""Quick Start Script for Hybrid Deployment"""
import asyncio
import sys
sys.path.insert(0, '.')

from open_source.core.modular_app_core import ModularAppCore, AppConfig, AppType
from private_quantum.quantum_intelligence.quantum_engine import QuantumIntelligenceEngine
from clone_engine.pattern_analyzer.reverse_engineer import ReverseEngineer

async def main():
    print("=" * 60)
    print("Master Sommelier - Hybrid Deployment Quick Start")
    print("=" * 60)
    
    # 1. Open Source Core
    print("\n1. Initializing Open Source Core...")
    core = ModularAppCore(AppConfig(name="Quick Start App", app_type=AppType.CUSTOM))
    await core.register_default_routes()
    print("   Core initialized!")
    
    # 2. Quantum Intelligence (Private)
    print("\n2. Loading Quantum Intelligence...")
    quantum = QuantumIntelligenceEngine()
    print("   Quantum engine ready!")
    
    # 3. Clone Engine
    print("\n3. Starting Clone Engine...")
    cloner = ReverseEngineer()
    print("   Clone engine ready!")
    
    print("\n" + "=" * 60)
    print("All systems operational!")
    print("Open Source: MIT License")
    print("Quantum: Private License")
    print("Enterprise: Commercial License")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())
