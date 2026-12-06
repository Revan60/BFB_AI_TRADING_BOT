from risk.risk_manager import (
    advanced_risk_check
)

print(
    "Normal Risk:",
    advanced_risk_check(
        1000,
        200,
        50
    )
)

print(
    "Böyük Mövqe:",
    advanced_risk_check(
        1000,
        500,
        50
    )
)

print(
    "Gündəlik Limit Aşılıb:",
    advanced_risk_check(
        1000,
        200,
        150
    )
)