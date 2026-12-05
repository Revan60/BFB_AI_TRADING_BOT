from indicators.decision_engine import (
    make_decision
)

decision = make_decision(
    rsi=83.33,
    macd=2.0,
    risk_status="ACTIVE"
)

print(
    f"Qərar: {decision}"
)