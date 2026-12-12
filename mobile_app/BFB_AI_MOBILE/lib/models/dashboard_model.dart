import 'portfolio_position.dart';

class DashboardModel {
  final String projectName;
  final String version;
  final String tradingMode;
  final double balance;
  final double freeCash;
  final double portfolioValue;
  final double totalCapital;
  final double highWaterMark;
  final double initialCapital;
  final double profit;
  final double profitPercent;
  final double drawdownPercent;
  final double drawdownLimit;
  final bool riskLocked;
  final String riskStatus;
  final double maxDrawdown;
  final double riskPercent;
  final double maxPositionSize;
  final int openPositionsCount;
  final List<PortfolioPosition> positions;

  DashboardModel({
    required this.projectName,
    required this.version,
    required this.tradingMode,
    required this.balance,
    required this.freeCash,
    required this.portfolioValue,
    required this.totalCapital,
    required this.highWaterMark,
    required this.initialCapital,
    required this.profit,
    required this.profitPercent,
    required this.drawdownPercent,
    required this.drawdownLimit,
    required this.riskLocked,
    required this.riskStatus,
    required this.maxDrawdown,
    required this.riskPercent,
    required this.maxPositionSize,
    required this.openPositionsCount,
    required this.positions,
  });

  factory DashboardModel.fromJson(Map<String, dynamic> json) {
    return DashboardModel(
      projectName: json['project_name'] ?? 'BFB AI Trading Bot',
      version: json['version'] ?? '1.0.0',
      tradingMode: json['trading_mode'] ?? 'demo',
      balance: (json['balance'] ?? 0).toDouble(),
      freeCash: (json['free_cash'] ?? 0).toDouble(),
      portfolioValue: (json['portfolio_value'] ?? 0).toDouble(),
      totalCapital: (json['total_capital'] ?? 0).toDouble(),
      highWaterMark: (json['high_water_mark'] ?? 0).toDouble(),
      initialCapital: (json['initial_capital'] ?? 1000).toDouble(),
      profit: (json['profit'] ?? 0).toDouble(),
      profitPercent: (json['profit_percent'] ?? 0).toDouble(),
      drawdownPercent: (json['drawdown_percent'] ?? 0).toDouble(),
      drawdownLimit: (json['drawdown_limit'] ?? 0).toDouble(),
      riskLocked: json['risk_locked'] ?? false,
      riskStatus: json['risk_status'] ?? 'unknown',
      maxDrawdown: (json['max_drawdown'] ?? 0.05).toDouble(),
      riskPercent: (json['risk_percent'] ?? 5).toDouble(),
      maxPositionSize: (json['max_position_size'] ?? 100).toDouble(),
      openPositionsCount: json['open_positions_count'] ?? 0,
      positions: (json['positions'] as List?)
          ?.map((p) => PortfolioPosition.fromJson(p))
          .toList() ?? [],
    );
  }
}
