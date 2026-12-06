import random


def simulate_trades(
    win_rate,
    simulations=100
):
    wins = 0
    losses = 0

    for _ in range(simulations):

        result = random.random()

        if result < (
            win_rate / 100
        ):
            wins += 1

        else:
            losses += 1

    return {
        "wins": wins,
        "losses": losses
    }