class PortfolioPosition {
  final String symbol;
  final int quantity;
  final double averagePrice;
  final double currentPrice;
  final double marketValue;
  final double unrealizedPnl;
  final double stopLoss;
  final double takeProfit;
  final double commission;
  final double entryCommission;
  final double exitCommission;
  final double roundTripCommission;
  final double grossRr;
  final double netRr;

  PortfolioPosition({
    required this.symbol,
    required this.quantity,
    required this.averagePrice,
    required this.currentPrice,
    required this.marketValue,
    required this.unrealizedPnl,
    this.stopLoss = 0,
    this.takeProfit = 0,
    this.commission = 0,
    this.entryCommission = 0,
    this.exitCommission = 0,
    this.roundTripCommission = 0,
    this.grossRr = 0,
    this.netRr = 0,
  });

  factory PortfolioPosition.fromJson(Map<String, dynamic> json) {
    return PortfolioPosition(
      symbol: json['symbol'] ?? '',
      quantity: (json['quantity'] ?? 0).toInt(),
      averagePrice: (json['average_price'] ?? 0).toDouble(),
      currentPrice: (json['current_price'] ?? 0).toDouble(),
      marketValue: (json['market_value'] ?? 0).toDouble(),
      unrealizedPnl: (json['unrealized_pnl'] ?? 0).toDouble(),
      stopLoss: (json['stop_loss'] ?? 0).toDouble(),
      takeProfit: (json['take_profit'] ?? 0).toDouble(),
      commission: (json['commission'] ?? 0).toDouble(),
      entryCommission: (json['entry_commission'] ?? json['commission'] ?? 0).toDouble(),
      exitCommission: (json['exit_commission'] ?? 0).toDouble(),
      roundTripCommission: (json['round_trip_commission'] ?? 0).toDouble(),
      grossRr: (json['gross_rr'] ?? 0).toDouble(),
      netRr: (json['net_rr'] ?? 0).toDouble(),
    );
  }

  double get pnlPercent {
    if (averagePrice == 0) return 0;
    return ((currentPrice - averagePrice) / averagePrice) * 100;
  }
}
