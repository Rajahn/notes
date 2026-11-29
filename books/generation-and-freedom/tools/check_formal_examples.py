#!/usr/bin/env python3
"""Finite checks of selected mathematical claims in the manuscript.

These computations supplement the proofs in the text. They verify only the
finite instances described below, not the corresponding general theorems.
"""

from itertools import product
from fractions import Fraction
import cmath
import json
import math


def has_infinite_path(x, transition, actions, safe, visited):
    """An infinite path in a finite graph exists iff a reachable cycle exists."""
    if x not in safe:
        return False
    if x in visited:
        return True
    return any(
        has_infinite_path(transition[x][a], transition, actions, safe, visited | {x})
        for a in actions[x]
    )


def main():
    states = range(3)
    actions = range(2)
    subsets = [
        {a for a, included in zip(actions, mask) if included}
        for mask in product([0, 1], repeat=2)
    ]
    observation_cases = 0
    for observation in product(range(2), repeat=3):
        readings = sorted(set(observation))
        for acceptable in product(subsets, repeat=3):
            exists = any(
                all(
                    dict(zip(readings, policy))[observation[x]] in acceptable[x]
                    for x in states
                )
                for policy in product(actions, repeat=len(readings))
            )
            intersection_condition = all(
                set.intersection(
                    *(acceptable[x] for x in states if observation[x] == reading)
                )
                for reading in readings
            )
            assert exists == bool(intersection_condition)
            observation_cases += 1

    closure_cases = 0
    for transition in product(states, repeat=3):
        for observation in product(range(2), repeat=3):
            readings = sorted(set(observation))
            exists = any(
                all(
                    observation[transition[x]]
                    == dict(zip(readings, coarse_rule))[observation[x]]
                    for x in states
                )
                for coarse_rule in product(readings, repeat=len(readings))
            )
            closure_condition = all(
                observation[x] != observation[z]
                or observation[transition[x]] == observation[transition[z]]
                for x in states
                for z in states
            )
            assert exists == closure_condition
            closure_cases += 1

    viability_cases = 0
    for size, vary_available_actions in [(2, True), (3, False)]:
        graph_states = range(size)
        action_sets = (
            list(product(subsets, repeat=size))
            if vary_available_actions
            else [tuple({0, 1} for _ in graph_states)]
        )
        for flat_transition in product(graph_states, repeat=2 * size):
            transition = [flat_transition[2 * x:2 * x + 2] for x in graph_states]
            for available in action_sets:
                for mask in product([0, 1], repeat=size):
                    safe = {x for x, included in zip(graph_states, mask) if included}
                    kernel = safe.copy()
                    while True:
                        reduced = {
                            x for x in kernel
                            if any(transition[x][a] in kernel for a in available[x])
                        }
                        if reduced == kernel:
                            break
                        kernel = reduced
                    cycle_reachable = {
                        x for x in graph_states
                        if has_infinite_path(x, transition, available, safe, set())
                    }
                    assert kernel == cycle_reachable
                    viability_cases += 1

    for numerator in range(-10, 61):
        gain = numerator / 20
        roots = (
            (1 + cmath.sqrt(1 - 4 * gain)) / 2,
            (1 - cmath.sqrt(1 - 4 * gain)) / 2,
        )
        stable = max(abs(root) for root in roots) < 1 - 1e-9
        assert stable == (0 < gain < 1)

    def performative_risk(parameter):
        return (1 - parameter / 2) ** 2 + parameter ** 2

    assert performative_risk(Fraction(2)) == 4
    assert performative_risk(Fraction(2, 5)) == Fraction(4, 5)
    assert 10 + 100 * .15 + .01 * 500 + 5 == 35
    assert 10 + 100 * .8 + .03 * 1000 + 5 == 125
    assert Fraction(120) * Fraction(2, 5) == 48

    # Compare the analytical inspection choice with a separately enumerated
    # cost grid, including zero avoidable loss and both endpoint optima.
    inspection_cases = 0
    for wage, alpha, p0, same_floor, damage, maximum in product(
        [.25, 1, 3], [.5, 2], [.1, .5], [False, True], [0, 1, 50], [.1, 3]
    ):
        floor = p0 if same_floor else 0
        marginal = alpha * damage * (p0 - floor)
        choice = 0 if marginal <= wage else min(
            maximum, math.log(marginal / wage) / alpha
        )
        def cost(hours):
            return wage * hours + damage * (
                floor + (p0 - floor) * math.exp(-alpha * hours)
            )
        grid_best = min(cost(maximum * j / 200) for j in range(201))
        assert cost(choice) <= grid_best + 1e-9
        inspection_cases += 1

    # Enumerate the outcome distribution, rather than assuming variances add.
    error_distribution_cases = 0
    for count, probability in product(
        range(1, 6), [Fraction(0), Fraction(1, 10), Fraction(1, 2), Fraction(1)]
    ):
        expectation = Fraction(0)
        second_moment = Fraction(0)
        for errors in product([0, 1], repeat=count):
            total = sum(errors)
            weight = probability ** total * (1 - probability) ** (count - total)
            expectation += total * weight
            second_moment += total ** 2 * weight
        assert expectation == count * probability
        assert second_moment - expectation ** 2 == (
            count * probability * (1 - probability)
        )
        common_second_moment = count ** 2 * probability
        assert common_second_moment - expectation ** 2 == (
            count ** 2 * probability * (1 - probability)
        )
        error_distribution_cases += 1

    training_cases = 0
    for depreciation, conversion, entrants, initial in product(
        [Fraction(1, 10), Fraction(1, 2), Fraction(1)],
        [Fraction(1, 2), Fraction(2)], [0, 10], [0, 50]
    ):
        actual = Fraction(initial)
        for period in range(1, 13):
            actual = (1 - depreciation) * actual + conversion * entrants
            closed = (
                (1 - depreciation) ** period * initial
                + conversion * entrants / depreciation
                * (1 - (1 - depreciation) ** period)
            )
            assert actual == closed
            training_cases += 1

    # Chapter 9: one-step covariance propagation for the stipulated linear
    # Gaussian process. Distributional independence also uses joint Gaussianity;
    # it is not inferred from zero covariance for arbitrary distributions.
    coupling = [[Fraction(0), Fraction(1, 2)],
                [Fraction(1, 2), Fraction(0)]]
    stationary = [[Fraction(1), Fraction(0)],
                  [Fraction(0), Fraction(1)]]
    noise = [[Fraction(3, 4), Fraction(0)],
             [Fraction(0), Fraction(3, 4)]]
    propagated = [
        [sum(coupling[i][a] * stationary[a][b] * coupling[j][b]
             for a in range(2) for b in range(2)) + noise[i][j]
         for j in range(2)]
        for i in range(2)
    ]
    assert propagated == stationary
    cross_time_covariance = sum(
        coupling[0][a] * stationary[a][1] for a in range(2)
    )
    assert cross_time_covariance == Fraction(1, 2)

    # Chapter 11: exhaust the four policies based only on the independent
    # color bit, averaging over all four equally likely environment states.
    semantic_channel_cases = 0
    for color_policy in product([0, 1], repeat=2):
        success = sum(
            Fraction(1, 4)
            for position, color in product([0, 1], repeat=2)
            if color_policy[color] == position
        )
        assert success == Fraction(1, 2)
        semantic_channel_cases += 1

    # Chapter 12: evaluate KL from the distributions over a finite grid;
    # the derivative argument in the chapter establishes the general minimum.
    approximation_cases = 0
    restricted_minimum = math.log(1.5)
    for numerator in range(1, 20):
        theta = Fraction(numerator, 20)
        approximate = (theta, 1 - theta, Fraction(0))
        posterior = (Fraction(1, 3),) * 3
        divergence = sum(
            float(q) * math.log(float(q / p))
            for q, p in zip(approximate, posterior) if q
        )
        assert divergence >= restricted_minimum - 1e-12
        assert (abs(divergence - restricted_minimum) < 1e-12) == (
            theta == Fraction(1, 2)
        )
        approximation_cases += 1

    # Chapter 13: enumerate all eight independent member outcomes. The action
    # A need not be correct or desirable; this is a probability of action.
    majority_cases = 0
    for numerator in range(11):
        probability = Fraction(numerator, 10)
        majority_a = Fraction(0)
        random_member_a = Fraction(0)
        for votes in product([0, 1], repeat=3):
            total = sum(votes)
            weight = probability ** total * (1 - probability) ** (3 - total)
            majority_a += (total >= 2) * weight
            random_member_a += Fraction(total, 3) * weight
        assert majority_a == 3 * probability ** 2 - 2 * probability ** 3
        assert random_member_a == probability
        majority_cases += 1

    # Chapter 18: enumerate joint choices, not only each person's marginal.
    # Exact fractions check coverage and an arbitrary common payoff table.
    exploration_cases = 0
    for people, methods in product(range(1, 6), range(1, 5)):
        payoff = [Fraction(j * j - 2 * j) for j in range(methods)]
        independent_coverage = Fraction(0)
        independent_first_payoff = Fraction(0)
        for choices in product(range(methods), repeat=people):
            weight = Fraction(1, methods ** people)
            independent_coverage += len(set(choices)) * weight
            independent_first_payoff += payoff[choices[0]] * weight
        shared_coverage = Fraction(0)
        shared_first_payoff = Fraction(0)
        for chosen in range(methods):
            choices = (chosen,) * people
            shared_coverage += Fraction(len(set(choices)), methods)
            shared_first_payoff += payoff[choices[0]] / methods
        assert independent_coverage == methods * (
            1 - Fraction(methods - 1, methods) ** people
        )
        assert shared_coverage == 1
        assert independent_first_payoff == shared_first_payoff
        if people == methods == 3:
            assert independent_coverage == Fraction(19, 9)
        exploration_cases += 1

    print(json.dumps({
        "observation_cases": observation_cases,
        "closure_cases": closure_cases,
        "viability_cases": viability_cases,
        "delayed_control_parameter_points": 71,
        "inspection_cost_cases": inspection_cases,
        "error_distribution_cases": error_distribution_cases,
        "training_recurrence_cases": training_cases,
        "gaussian_stationary_coupling_example": "passed",
        "irrelevant_channel_policy_cases": semantic_channel_cases,
        "restricted_approximation_grid_points": approximation_cases,
        "majority_action_probability_cases": majority_cases,
        "joint_exploration_cases": exploration_cases,
        "numeric_examples": "passed",
        "scope": "Finite instance checks; the general proofs are in the manuscript."
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
