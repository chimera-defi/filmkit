#!/usr/bin/env python3
"""verify_math.py: Exact enumeration + 100,000-trial Monte Carlo verification for Monty Hall (3 doors & 100 doors)."""
from fractions import Fraction
import random


def exact_monty(n_doors: int) -> tuple[Fraction, Fraction]:
    """Exact win probability for Stay and Switch when host opens (n_doors - 2) goat doors."""
    # Without loss of generality, player picks Door 0; car is uniformly at 0..n_doors-1.
    stay_wins = 0
    switch_wins = 0
    for car in range(n_doors):
        if car == 0:
            stay_wins += 1
        else:
            # Host opens all other goat doors, leaving only Door 0 and Door `car`.
            switch_wins += 1
    return Fraction(stay_wins, n_doors), Fraction(switch_wins, n_doors)


def monte_carlo_monty(n_doors: int, trials: int = 100_000, seed: int = 20261208) -> tuple[float, float]:
    """Seeded Monte Carlo simulation of Monty Hall modeling the host opening (n_doors - 2) goat doors."""
    rng = random.Random(seed)
    stay_wins = 0
    switch_wins = 0
    for _ in range(trials):
        car = rng.randrange(n_doors)
        pick = rng.randrange(n_doors)
        # Host may only open doors that are neither the player's pick nor the car.
        if pick == car:
            # (n_doors - 1) goat doors available; host opens (n_doors - 2), leaving 1 goat door closed.
            other_doors = [d for d in range(n_doors) if d != pick]
            switch_door = rng.choice(other_doors)
        else:
            # Exactly (n_doors - 2) goat doors available; host opens all of them, leaving `car` closed.
            switch_door = car
        if pick == car:
            stay_wins += 1
        if switch_door == car:
            switch_wins += 1
    return stay_wins / trials, switch_wins / trials


def main() -> None:
    trials = 100_000

    # 3-door Monty Hall
    stay_3, switch_3 = exact_monty(3)
    mc_stay_3, mc_switch_3 = monte_carlo_monty(3, trials=trials, seed=20261208)
    assert stay_3 == Fraction(1, 3), f"Expected 1/3, got {stay_3}"
    assert switch_3 == Fraction(2, 3), f"Expected 2/3, got {switch_3}"
    assert switch_3 / stay_3 == 2, "Switching must exactly double odds"
    assert abs(mc_stay_3 - float(stay_3)) < 0.005, f"MC stay {mc_stay_3} drifted from 1/3"
    assert abs(mc_switch_3 - float(switch_3)) < 0.005, f"MC switch {mc_switch_3} drifted from 2/3"

    # 100-door Monty Hall
    stay_100, switch_100 = exact_monty(100)
    mc_stay_100, mc_switch_100 = monte_carlo_monty(100, trials=trials, seed=20261209)
    assert stay_100 == Fraction(1, 100), f"Expected 1/100, got {stay_100}"
    assert switch_100 == Fraction(99, 100), f"Expected 99/100, got {switch_100}"
    assert abs(mc_stay_100 - float(stay_100)) < 0.005, f"MC stay100 {mc_stay_100} drifted from 1/100"
    assert abs(mc_switch_100 - float(switch_100)) < 0.005, f"MC switch100 {mc_switch_100} drifted from 99/100"

    print("Monty Hall Math Verification: PASS")
    print(f"  3-door exact:   Stay = {stay_3} ({float(stay_3)*100:.1f}%), Switch = {switch_3} ({float(switch_3)*100:.1f}%), Ratio = {float(switch_3/stay_3):.1f}x")
    print(f"  3-door MC ({trials:,}): Stay = {mc_stay_3*100:.2f}%, Switch = {mc_switch_3*100:.2f}%")
    print(f"  100-door exact: Stay = {stay_100} ({float(stay_100)*100:.1f}%), Switch = {switch_100} ({float(switch_100)*100:.1f}%), Ratio = {float(switch_100/stay_100):.1f}x")
    print(f"  100-door MC ({trials:,}): Stay = {mc_stay_100*100:.2f}%, Switch = {mc_switch_100*100:.2f}%")


if __name__ == "__main__":
    main()
