DAILY_LOSS_LIMIT = 100.0


def get_daily_loss_limit():
    """
    Gündəlik maksimum zərər limiti.
    """

    return DAILY_LOSS_LIMIT


def check_daily_loss(
    current_loss
):
    """
    Günlük zərər limiti keçilib-keçilməyib.
    """

    limit = get_daily_loss_limit()

    return current_loss >= limit