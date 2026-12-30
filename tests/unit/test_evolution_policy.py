from types import SimpleNamespace

from src.ai.evolution_policy import EvolutionPolicy


def _trial(success: bool, errors=None, warnings=None):
    return SimpleNamespace(
        agent_id="safe_repair_loop",
        success=success,
        errors=errors or [],
        warnings=warnings or [],
    )


def test_quick_gate_promotes_one_success(tmp_path):
    policy = EvolutionPolicy(tmp_path)
    decision = policy.evaluate([_trial(True)])

    assert decision.level == "quick"
    assert decision.promote
    assert decision.success_rate == 1.0


def test_intermediate_gate_requires_three_trials_and_eighty_percent(tmp_path):
    policy = EvolutionPolicy(tmp_path)
    decision = policy.evaluate(
        [_trial(True), _trial(True), _trial(True), _trial(True), _trial(False)]
    )

    assert decision.level == "intermediate"
    assert decision.promote
    assert decision.success_rate == 0.8


def test_critical_failure_blocks_promotion(tmp_path):
    policy = EvolutionPolicy(tmp_path)
    decision = policy.evaluate(
        [_trial(True), _trial(True), _trial(False, warnings=["critical rollback"])]
    )

    assert decision.level == "blocked"
    assert not decision.promote
    assert decision.critical_failures == 1


def test_slow_gate_is_disabled_by_project_config(tmp_path):
    policy = EvolutionPolicy(tmp_path)
    trials = [_trial(True) for _ in range(10)]
    decision = policy.evaluate(trials)

    assert decision.level == "intermediate"
    assert decision.promote
