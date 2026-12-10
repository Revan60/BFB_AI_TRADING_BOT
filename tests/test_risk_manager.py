from risk.risk_manager import (
    get_risk_status,
    check_risk_lock
)

print(get_risk_status(1000))
print(check_risk_lock(1000))