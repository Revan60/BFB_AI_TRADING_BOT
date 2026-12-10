def calculate_position_size(
    capital,
    risk_percent,
    entry_price,
    stop_loss_price
):
    """
    Mövqe ölçüsünü hesablayır.
    """

    risk_amount = capital * (risk_percent / 100)

    stop_distance = abs(
        entry_price - stop_loss_price
    )

    if stop_distance == 0:
        return 0

    position_size = int(
        risk_amount / stop_distance
    )

    if position_size < 1:
        return 1

    return position_size