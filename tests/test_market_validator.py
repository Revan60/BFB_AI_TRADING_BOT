from market.market_validator import (
    validate_price,
    validate_volume
)

print(
    validate_price(
        100
    )
)

print(
    validate_price(
        -1
    )
)

print(
    validate_volume(
        1000
    )
)

print(
    validate_volume(
        -100
    )
)