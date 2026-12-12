import 'dart:async';
import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import 'package:web_socket_channel/web_socket_channel.dart';
import '../models/dashboard_model.dart';
import '../models/portfolio_position.dart';
import '../models/risk_status.dart';

class ApiService extends ChangeNotifier {
  final String baseUrl;
  final String wsUrl;

  ApiService({this.baseUrl = 'http://10.0.2.2:8000', this.wsUrl = 'ws://10.0.2.2:8000'});

  WebSocketChannel? _channel;
  StreamSubscription? _subscription;

  bool get isConnected => _channel != null;

  /// Canlı balans/portfel/risk axınına qoşulur (hər 5 saniyədən bir backenddən).
  void connectLiveStream(void Function(Map<String, dynamic>) onData) {
    _channel = WebSocketChannel.connect(Uri.parse('$wsUrl/ws/live'));
    _subscription = _channel!.stream.listen(
      (event) {
        try {
          final data = (event as String).isNotEmpty
              ? _parseJson(event)
              : <String, dynamic>{};
          onData(data);
        } catch (e) {
          debugPrint('WebSocket parse xətası: $e');
        }
      },
      onError: (e) {
        debugPrint('WebSocket xətası: $e');
        disconnect();
      },
      onDone: () {
        debugPrint('WebSocket bağlantısı bağlandı.');
        _channel = null;
        _subscription = null;
      },
    );
    notifyListeners();
  }

  void disconnect() {
    _subscription?.cancel();
    _subscription = null;
    _channel?.sink.close();
    _channel = null;
    notifyListeners();
  }

  Map<String, dynamic> _parseJson(String event) {
    try {
      return Map<String, dynamic>.from(
        // ignore: avoid_dynamic_calls
        (jsonDecode(event) as Map),
      );
    } catch (_) {
      return <String, dynamic>{};
    }
  }

  /// Mövcud WebSocket mesajı ilə DashboardModel qurmaq üçün yararlı helper.
  DashboardModel? dashboardFromWs(Map<String, dynamic> data) {
    try {
      return DashboardModel(
        projectName: data['project_name'] ?? 'BFB AI Trading Bot',
        version: data['version'] ?? '1.0.0',
        tradingMode: data['trading_mode'] ?? 'demo',
        balance: (data['balance'] ?? 0).toDouble(),
        freeCash: (data['free_cash'] ?? 0).toDouble(),
        portfolioValue: (data['portfolio_value'] ?? 0).toDouble(),
        totalCapital: (data['total_capital'] ?? 0).toDouble(),
        highWaterMark: (data['high_water_mark'] ?? 0).toDouble(),
        initialCapital: (data['initial_capital'] ?? 1000).toDouble(),
        profit: (data['profit'] ?? 0).toDouble(),
        profitPercent: (data['profit_percent'] ?? 0).toDouble(),
        drawdownPercent: (data['drawdown_percent'] ?? 0).toDouble(),
        drawdownLimit: (data['drawdown_limit'] ?? 0).toDouble(),
        riskLocked: data['risk_locked'] ?? false,
        riskStatus: data['risk_status'] ?? 'unknown',
        maxDrawdown: (data['max_drawdown'] ?? 0.05).toDouble(),
        riskPercent: (data['risk_percent'] ?? 5).toDouble(),
        maxPositionSize: (data['max_position_size'] ?? 100).toDouble(),
        openPositionsCount: data['open_positions_count'] ?? 0,
        positions: (data['positions'] as List?)
            ?.map((p) => PortfolioPosition.fromJson(Map<String, dynamic>.from(p)))
            .toList() ?? [],
      );
    } catch (e) {
      debugPrint('WS model xətası: $e');
      return null;
    }
  }

  Future<http.Response> get(String path, {Map<String, String>? headers}) async {
    return http.get(
      Uri.parse('$baseUrl$path'),
      headers: headers ?? {'Content-Type': 'application/json'},
    );
  }

  Future<http.Response> put(String path,
      {required Map<String, dynamic> body, Map<String, String>? headers}) async {
    return http.put(
      Uri.parse('$baseUrl$path'),
      headers: headers ?? {'Content-Type': 'application/json'},
      body: jsonEncode(body),
    );
  }

  Future<http.Response> post(String path,
      {required Map<String, dynamic> body, Map<String, String>? headers}) async {
    return http.post(
      Uri.parse('$baseUrl$path'),
      headers: headers ?? {'Content-Type': 'application/json'},
      body: jsonEncode(body),
    );
  }
}
