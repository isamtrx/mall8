"""Compare draw rules against a player who counts and never looks at the scene.

Usage: python -I tools/variantes_tirage.py
Each rule draws uniformly among the packets that respect the run limit, like the core.
"""
import random
import sys
from functools import lru_cache

ATTEMPTS = 300_000


@lru_cache(maxsize=None)
def completions(a, n, last, run, cap):
    """Number of valid ways to finish a packet with a anomalies and n normals left."""
    if a == 0 and n == 0:
        return 1
    total = 0
    for kind, left in ((1, a), (0, n)):
        if left:
            streak = run + 1 if kind == last else 1
            if streak <= cap:
                total += completions(a - kind, n - (1 - kind), kind, streak, cap)
    return total


def measure(pack, cap, seed=8):
    rng = random.Random(seed)
    a = n = run = 0
    last = -1
    level, wins, attempts, visits, certain = 8, 0, 0, 0, 0
    while attempts < ATTEMPTS:
        if pack and a == 0 and n == 0:
            a = n = pack // 2
        weights = {}
        for kind in (1, 0):
            streak = run + 1 if kind == last else 1
            if streak > cap or (pack and not (a if kind else n)):
                weights[kind] = 0
            elif pack:
                weights[kind] = completions(a - kind, n - (1 - kind), kind, streak, cap)
            else:
                weights[kind] = 1
        chance = weights[1] / (weights[1] + weights[0])
        truth = 1 if rng.random() < chance else 0
        guess = rng.randrange(2) if chance == 0.5 else int(chance > 0.5)
        visits += 1
        certain += chance in (0.0, 1.0)
        run = run + 1 if truth == last else 1
        last = truth
        if pack:
            a -= truth
            n -= 1 - truth
        if guess == truth:
            level -= 1
            if level == 0:
                wins, attempts, level = wins + 1, attempts + 1, 8
        else:
            attempts, level = attempts + 1, 8
    return 100 * wins / attempts, 100 * certain / visits


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    print("Joueur qui compte sans regarder ; référence pile ou face : 0,39 % par tentative.")
    for label, pack, cap in (
        ("Cahier : paquets 4/4, série max 2", 8, 2),
        ("Paquets 4/4, série max 3", 8, 3),
        ("Paquets 8/8, série max 3", 16, 3),
        ("Retenue : sans paquet, série max 3", 0, 3),
        ("Sans paquet, série max 4", 0, 4),
    ):
        success, certain = measure(pack, cap)
        print(f"{label:36s} sortie par tentative {success:5.2f} % | réponse certaine {certain:4.1f} %")


if __name__ == "__main__":
    main()
