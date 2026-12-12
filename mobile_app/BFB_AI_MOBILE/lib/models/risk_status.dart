class RiskStatus {
  final String riskStatus;
  final bool riskLocked;
  final double totalCapital;
  final double highWaterMark;
  final double drawdownLimit;
  final double drawdownPercent;
  final double maxDrawdown;
  final double riskPercent;
  final double maxPositionSize;
  final List<Map<String, dynamic>> recentEvents;

  RiskStatus({
    required this.riskStatus,
    required this.riskLocked,
    required this.totalCapital,
    required this.highWaterMark,
    required this.drawdownLimit,
    required this.drawdownPercent,
    required this.maxDrawdown,
    required this.riskPercent,
    required this.maxPositionSize,
    required this.recentEvents,
  });

  factory RiskStatus.fromJson(Map<String, dynamic> json) {
    return RiskStatus(
      riskStatus: json['risk_status'] ?? 'unknown',
      riskLocked: json['risk_locked'] ?? false,
      totalCapital: (json['total_capital'] ?? 0).toDouble(),
      highWaterMark: (json['high_water_mark'] ?? 0).toDouble(),
      drawdownLimit: (json['drawdown_limit'] ?? 0).toDouble(),
      drawdownPercent: (json['drawdown_percent'] ?? 0).toDouble(),
      maxDrawdown: (json['max_drawdown'] ?? 0.05).toDouble(),
      riskPercent: (json['risk_percent'] ?? 5).toDouble(),
      maxPositionSize: (json['max_position_size'] ?? 100).toDouble(),
      recentEvents: (json['recent_events'] as List?)
          ?.map((e) => Map<String, dynamic>.from(e))
          .toList() ?? [],
    );
  }
}
