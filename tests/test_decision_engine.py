from indicators.decision_engine import (
    make_decision
)

print(
    make_decision(
        25,
        1.5,
        "ACTIVE",
        "BULLISH"
    )
)

print(
    make_decision(
        80,
        -1.5,
        "ACTIVE",
        "BEARISH"
    )
)