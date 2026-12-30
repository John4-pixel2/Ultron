#!/usr/bin/env python3
"""
Quick Master Somalier Test

Tests the installed Master Somalier package.
"""

import sys
from pathlib import Path


def test_master_somalier_import():
    """Test Master Somalier import."""
    try:
        # Try to import the core module
        from master_somalier.core.somalier import MasterSomalierCore

        print("✅ Master Somalier Core Successfully Imported!")
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False


def test_package_info():
    """Test package information."""
    try:
        import pkg_resources

        # Get package info
        package = pkg_resources.get_distribution("master-somalier")
        print(f"✅ Package: {package.project_name}")
        print(f"✅ Version: {package.version}")
        print(f"✅ Location: {package.location}")
        return True
    except Exception as e:
        print(f"❌ Package info failed: {e}")
        return False


def test_entry_points():
    """Test entry points."""
    try:
        import pkg_resources

        # Get entry points
        entry_points = pkg_resources.get_entry_map("master-somalier")
        print("✅ Entry Points:")
        for ep_name, ep in entry_points.items():
            print(f"   • {ep_name}: {ep}")
        return True
    except Exception as e:
        print(f"❌ Entry points failed: {e}")
        return False


def main():
    """Main test function."""
    print("🧪 QUICK MASTER SOMALIER PACKAGE TEST")
    print("=" * 60)

    tests = [
        ("Package Info", test_package_info),
        ("Entry Points", test_entry_points),
        ("Core Import", test_master_somalier_import),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        if test_func():
            passed += 1
        else:
            print(f"❌ {test_name} failed")

    print(f"\n📊 Test Results: {passed}/{total} passed")

    if passed == total:
        print("🎉 All tests passed! Master Somalier package is working!")
    else:
        print("⚠️  Some tests failed. Check the installation.")

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
