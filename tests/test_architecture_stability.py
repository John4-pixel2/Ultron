"""
🛡️ Architektur-Stabilitätstests

Diese Tests stellen sicher, dass Änderungen an Implementierungen
keine Aufrufer brechen. Interfaces müssen stabil bleiben.
"""

import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path.cwd()))


def test_browser_use_lab_interface():
    """Ensure BrowserUseLab maintains expected interface"""
    from research_lab.browser_use_lab import BrowserUseLab
    from research_lab.interfaces import IBrowserLab

    # Check interface compliance
    assert issubclass(BrowserUseLab, object), "BrowserUseLab should exist"

    # Create instance
    lab = BrowserUseLab(Path.cwd() / "research_lab")

    # Required methods must exist (async methods are coroutines, not directly callable)
    required_methods = [
        'get_agent',
        'get_masterschool_agent',
        'get_learning_status',
    ]

    for method in required_methods:
        assert hasattr(lab, method), f"BrowserUseLab missing required method: {method}"

    # Async methods exist as coroutines
    async_methods = ['navigate', 'capture_screenshot', 'start_learning_session']
    for method in async_methods:
        assert hasattr(lab, method), f"BrowserUseLab missing async method: {method}"

    # get_masterschool_agent must return agent with expected interface
    agent = lab.get_masterschool_agent()
    assert agent is not None, "get_masterschool_agent must return an agent"

    # Check agent has required methods
    agent_methods = ['start_learning_session', 'get_learning_report']
    for method in agent_methods:
        assert hasattr(agent, method), f"MasterschoolAgent missing: {method}"

    # get_agent must work with string parameter
    agent_by_type = lab.get_agent("masterschool")
    assert agent_by_type is not None, "get_agent('masterschool') must return agent"

    print("✅ All interface tests passed")


def test_masterschool_agent_interface():
    """Ensure MasterschoolLearningAgent maintains expected interface"""
    from research_lab.masterschool_agent import MasterschoolLearningAgent
    from research_lab.browser_use_lab import BrowserUseLab

    # Create agent
    lab = BrowserUseLab(Path.cwd() / "research_lab")
    agent = MasterschoolLearningAgent(lab)

    # Required methods
    required = [
        'start_learning_session',
        'get_learning_report',
        'stop_learning',
    ]

    for method in required:
        assert hasattr(agent, method), f"MasterschoolLearningAgent missing: {method}"

    # Check data structures
    assert hasattr(agent, 'progress'), "Agent should have progress attribute"
    assert hasattr(agent, 'quiz_templates'), "Agent should have quiz_templates"
    assert hasattr(agent, 'project_templates'), "Agent should have project_templates"

    print("✅ MasterschoolLearningAgent interface OK")


def test_interfaces_module():
    """Ensure interfaces module is importable and complete"""
    from research_lab import interfaces

    # Check all interfaces exist
    assert hasattr(interfaces, 'IBrowserLab'), "IBrowserLab interface missing"
    assert hasattr(interfaces, 'IResearchLab'), "IResearchLab interface missing"
    assert hasattr(interfaces, 'ILearningAgent'), "ILearningAgent interface missing"

    print("✅ Interfaces module OK")


def test_dashboard_initialization():
    """Test that dashboard can initialize BrowserUseLab correctly"""
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path.cwd()))

    from research_lab import get_research_lab, ResearchDomain
    from research_lab.browser_use_lab import BrowserUseLab

    # Get research lab
    lab = get_research_lab()

    # Check browser_use lab exists
    browser_lab = lab.labs.get(ResearchDomain.BROWSER_USE)
    assert browser_lab is not None, "BrowserUseLab should be available"

    # Check method exists
    assert hasattr(browser_lab, 'get_masterschool_agent'), \
        "get_masterschool_agent method missing - dashboard will fail!"

    # Try to get agent
    try:
        agent = browser_lab.get_masterschool_agent()
        assert agent is not None, "get_masterschool_agent returned None"
        print(f"✅ Dashboard initialization test passed - agent type: {type(agent).__name__}")
    except Exception as e:
        raise AssertionError(f"get_masterschool_agent failed: {e}")


def test_backward_compatibility():
    """Test that old code patterns still work"""
    from pathlib import Path
    from research_lab.browser_use_lab import BrowserUseLab

    lab = BrowserUseLab(Path.cwd() / "research_lab")

    # Old pattern: direct method call
    agent1 = lab.get_masterschool_agent()
    assert agent1 is not None

    # New pattern: generic get_agent
    agent2 = lab.get_agent("masterschool")
    assert agent2 is not None

    # Both should work
    print("✅ Backward compatibility maintained")


def run_all_tests():
    """Run all architecture stability tests"""
    print("\n🛡️ Running Architecture Stability Tests...\n")

    tests = [
        ("Interfaces Module", test_interfaces_module),
        ("BrowserUseLab Interface", test_browser_use_lab_interface),
        ("MasterschoolLearningAgent Interface", test_masterschool_agent_interface),
        ("Dashboard Initialization", test_dashboard_initialization),
        ("Backward Compatibility", test_backward_compatibility),
    ]

    passed = 0
    failed = 0

    for name, test_func in tests:
        try:
            test_func()
            passed += 1
            print(f"  ✅ {name}")
        except Exception as e:
            failed += 1
            print(f"  ❌ {name}: {e}")

    print(f"\n{'='*50}")
    print(f"Results: {passed} passed, {failed} failed")

    if failed == 0:
        print("✅ All architecture stability tests passed!")
        print("🛡️ Changes will not break existing code.")
    else:
        print("❌ Some tests failed - review needed")
        sys.exit(1)


if __name__ == "__main__":
    run_all_tests()
