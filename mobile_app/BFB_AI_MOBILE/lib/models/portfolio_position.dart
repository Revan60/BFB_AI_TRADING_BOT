class PortfolioPosition {
  final String symbol;
  final int quantity;
  final double averagePrice;
  final double currentPrice;
  final double marketValue;
  final double unrealizedPnl;

  PortfolioPosition({
    required this.symbol,
    required this.quantity,
    required this.averagePrice,
    required this.currentPrice,
    required this.marketValue,
    required this.unrealizedPnl,
  });

  factory PortfolioPosition.fromJson(Map<String, dynamic> json) {
    return PortfolioPosition(
      symbol: json['symbol'] ?? '',
      quantity: (json['quantity'] ?? 0).toInt(),
      averagePrice: (json['average_price'] ?? 0).toDouble(),
      currentPrice: (json['current_price'] ?? 0).toDouble(),
      marketValue: (json['market_value'] ?? 0).toDouble(),
      unrealizedPnl: (json['unrealized_pnl'] ?? 0).toDouble(),
    );
  }

  double get pnlPercent {
    if (averagePrice == 0) return 0;
    return ((currentPrice - averagePrice) / averagePrice) * 100;
  }
}
