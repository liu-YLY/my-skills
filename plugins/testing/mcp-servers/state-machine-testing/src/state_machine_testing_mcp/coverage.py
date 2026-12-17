"""check_coverage 实现：覆盖度检查。"""

from __future__ import annotations

from .generators import ALL_SCENARIO_TYPES, assess_applicability
from .schemas import CoverageReport, ScenarioList, StateMachine, CoverageContext, EvidenceType, failure_target_is_consistent
from .layers import layered_coverage


def check_coverage(state_machine: StateMachine, scenarios: ScenarioList, context: CoverageContext | None = None) -> CoverageReport:
    """覆盖度检查。

    Args:
        state_machine: 状态机模型
        scenarios: 场景清单

    Returns:
        CoverageReport: 覆盖度报告
    """
    # A reference narrows candidates; it never bypasses structural matching.
    covered_transitions: set[int] = set()
    covered_forbidden: set[int] = set()
    unmatched: list[str] = []
    for scenario in scenarios.scenarios:
        matches: list[int] = []
        if scenario.risk_type == "legal_transition":
            for index, transition in enumerate(state_machine.transitions):
                if scenario.transition_id and scenario.transition_id != transition.id:
                    continue
                if (scenario.current_state == transition.from_state
                        and scenario.trigger_event == transition.event
                        and scenario.expected_target_state == transition.to_state
                        and set(scenario.guard_conditions) == set(transition.guards)):
                    matches.append(index)
            if len(matches) == 1:
                covered_transitions.add(matches[0])
            else:
                unmatched.append(scenario.id)
        elif scenario.risk_type == "illegal_transition":
            for index, forbidden in enumerate(state_machine.forbidden):
                if scenario.forbidden_id and scenario.forbidden_id != forbidden.id:
                    continue
                target = scenario.attempted_target_state
                target_matches = target == forbidden.to_state and target != "*"
                if forbidden.to_state == "*" and target in {s.name for s in state_machine.states}:
                    target_matches = True
                if (scenario.current_state == forbidden.from_state
                        and scenario.expected_target_state == forbidden.from_state
                        and target is not None and target_matches):
                    matches.append(index)
            if len(matches) == 1:
                covered_forbidden.add(matches[0])
            else:
                unmatched.append(scenario.id)

    total_transitions = len(state_machine.transitions)
    transition_coverage = len(covered_transitions) / total_transitions if total_transitions else 0.0
    total_forbidden = len(state_machine.forbidden)
    forbidden_coverage = len(covered_forbidden) / total_forbidden if total_forbidden else 0.0
    uncovered_transitions = [
        f"{t.id}: {t.from_state}→{t.to_state}:{t.event} guards={t.guards}"
        for index, t in enumerate(state_machine.transitions) if index not in covered_transitions
    ]

    # 3. scenario_type_coverage: 10 类场景类型分布
    type_coverage: dict[str, int] = {t: 0 for t in ALL_SCENARIO_TYPES}
    for s in scenarios.scenarios:
        type_coverage[s.risk_type] = type_coverage.get(s.risk_type, 0) + 1

    missing_scenario_types = [t for t, count in type_coverage.items() if count == 0]

    applicability = assess_applicability(state_machine)
    for risk, item in scenarios.scenario_applicability.items():
        if risk not in state_machine.scenario_applicability:
            applicability[risk] = item

    qualified_types, qualified_covered = set(), set()
    unconfirmed = []
    for scenario in scenarios.scenarios:
        qualified = (scenario.id not in unmatched and scenario.evidence_type.value != "待确认"
                     and scenario.expected_target_state in {state.name for state in state_machine.states}
                     and failure_target_is_consistent(state_machine, scenario))
        if qualified and scenario.risk_type == "timeout_retry":
            # 旧版会把正常目标写成超时后的推断值，不能据此填补覆盖缺口。
            qualified = (applicability["timeout_retry"].status == "applicable"
                         and scenario.evidence_type == EvidenceType.EXPLICIT
                         and bool(scenario.source.strip()))
        if qualified and scenario.risk_type == "legal_transition":
            matches = [index for index, transition in enumerate(state_machine.transitions)
                       if (not scenario.transition_id or scenario.transition_id == transition.id)
                       and scenario.current_state == transition.from_state
                       and scenario.trigger_event == transition.event
                       and scenario.expected_target_state == transition.to_state
                       and set(scenario.guard_conditions) == set(transition.guards)]
            qualified = len(matches) == 1 and state_machine.transitions[matches[0]].evidence_type.value != "待确认"
            if qualified:
                qualified_covered.add(matches[0])
        if qualified and scenario.risk_type == "illegal_transition":
            target = scenario.attempted_target_state
            matches = [index for index, rule in enumerate(state_machine.forbidden)
                       if (not scenario.forbidden_id or scenario.forbidden_id == rule.id)
                       and scenario.current_state == rule.from_state
                       and scenario.expected_target_state == rule.from_state
                       and target is not None and (target == rule.to_state or (
                           rule.to_state == "*" and target in {state.name for state in state_machine.states}))]
            qualified = len(matches) == 1 and state_machine.forbidden[matches[0]].evidence_type.value != "待确认"
        if qualified:
            qualified_types.add(scenario.risk_type)
        else:
            unconfirmed.append(scenario.id)

    # 4. evidence_distribution: 依据类型分布
    evidence_dist: dict[str, int] = {"需求明确": 0, "合理推理": 0, "待确认": 0}
    for s in scenarios.scenarios:
        evidence_dist[s.evidence_type.value] = (
            evidence_dist.get(s.evidence_type.value, 0) + 1
        )

    return CoverageReport(
        transition_coverage=round(transition_coverage, 3),
        layers=layered_coverage(state_machine, scenarios, context, qualified_covered, unmatched + unconfirmed),
        forbidden_coverage=round(forbidden_coverage, 3),
        scenario_type_coverage=type_coverage,
        evidence_distribution=evidence_dist,
        uncovered_transitions=uncovered_transitions,
        missing_scenario_types=missing_scenario_types,
        unmatched_scenarios=unmatched,
        scenario_applicability=applicability,
        applicable_missing_scenario_types=[risk for risk, item in applicability.items()
                                           if item.status == "applicable" and risk not in qualified_types],
        not_applicable_scenario_types=[risk for risk, item in applicability.items()
                                      if item.status == "not_applicable"],
        unknown_scenario_types=[risk for risk, item in applicability.items() if item.status == "unknown"],
    )
