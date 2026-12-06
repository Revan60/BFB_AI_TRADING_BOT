from risk.market_safety import (
    market_safety_check
)

print(
    market_safety_check(
        100,
        101
    )
)

print(
    market_safety_check(
        100,
        200
    )
)

print(
    market_safety_check(
        100,
        -5
    )
)