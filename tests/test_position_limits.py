from risk.position_limits import (
    get_max_position_percent,
    check_position_limit
)

print(
    "Maksimum Mövqe Faizi:",
    get_max_position_percent()
)

print(
    "200 AZN Mövqe:",
    check_position_limit(
        1000,
        200
    )
)

print(
    "300 AZN Mövqe:",
    check_position_limit(
        1000,
        300
    )
)

print(
    "500 AZN Mövqe:",
    check_position_limit(
        1000,
        500
    )
)