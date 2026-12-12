import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import '../models/dashboard_model.dart';
import '../models/portfolio_position.dart';
import '../models/risk_status.dart';

class AppProvider extends ChangeNotifier {
  final String baseUrl;

  AppProvider({this.baseUrl = 'http://10.0.2.2:8000'});

  // ---- State ----
  DashboardModel? _dashboard;
  List<PortfolioPosition> _positions = [];
  RiskStatus? _riskStatus;
  bool _isLoading = false;
  String? _error;
  String _token = '';

  DashboardModel? get dashboard => _dashboard;
  List<PortfolioPosition> get positions => _positions;
  RiskStatus? get riskStatus => _riskStatus;
  bool get isLoading => _isLoading;
  String? get error => _error;
  String get token => _token;

  void setToken(String token) {
    _token = token;
    notifyListeners();
  }

  Map<String, String> get _headers => {
    'Content-Type': 'application/json',
    if (_token.isNotEmpty) 'Authorization': 'Bearer $_token',
  };

  Future<void> fetchDashboard() async {
    _setLoading(true);
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/dashboard'),
        headers: _headers,
      );
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        _dashboard = DashboardModel.fromJson(data);
        _positions = (data['positions'] as List?)
                ?.map((p) => PortfolioPosition.fromJson(p))
                .toList() ??
            [];
        _error = null;
      } else {
        _error = 'Dashboard xətası: ${response.statusCode}';
      }
    } catch (e) {
      _error = 'Serverə qoşula bilmədi: $e';
    } finally {
      _setLoading(false);
    }
  }

  Future<void> fetchPositions() async {
    _setLoading(true);
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/portfolio'),
        headers: _headers,
      );
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        _positions = (data['positions'] as List)
            .map((p) => PortfolioPosition.fromJson(p))
            .toList();
        _error = null;
      } else {
        _error = 'Portfel xətası: ${response.statusCode}';
      }
    } catch (e) {
      _error = 'Serverə qoşula bilmədi: $e';
    } finally {
      _setLoading(false);
    }
  }

  Future<void> fetchRisk() async {
    _setLoading(true);
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/risk'),
        headers: _headers,
      );
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        _riskStatus = RiskStatus.fromJson(data);
        _error = null;
      } else {
        _error = 'Risk xətası: ${response.statusCode}';
      }
    } catch (e) {
      _error = 'Serverə qoşula bilmədi: $e';
    } finally {
      _setLoading(false);
    }
  }

  Future<bool> updateRiskSettings({
    double? riskPercent,
    double? maxDrawdown,
    double? maxPositionSize,
    bool? telegramNotifications,
  }) async {
    _setLoading(true);
    try {
      final body = <String, dynamic>{};
      if (riskPercent != null) body['risk_percent'] = riskPercent;
      if (maxDrawdown != null) body['max_drawdown'] = maxDrawdown;
      if (maxPositionSize != null) body['max_position_size'] = maxPositionSize;
      if (telegramNotifications != null) {
        body['telegram_notifications'] = telegramNotifications;
      }

      final response = await http.put(
        Uri.parse('$baseUrl/settings'),
        headers: _headers,
        body: jsonEncode(body),
      );

      if (response.statusCode == 200) {
        await fetchRisk();
        return true;
      }
      _error = 'Ayarlar yenilənmədi: ${response.statusCode}';
      return false;
    } catch (e) {
      _error = 'Serverə qoşula bilmədi: $e';
      return false;
    } finally {
      _setLoading(false);
    }
  }

  Future<bool> unlockRisk({required bool confirmation}) async {
    _setLoading(true);
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/risk/unlock'),
        headers: _headers,
        body: jsonEncode({'confirmation': confirmation}),
      );

      if (response.statusCode == 200) {
        await fetchRisk();
        return true;
      }
      _error = 'Kilid açılmadı: ${response.statusCode}';
      return false;
    } catch (e) {
      _error = 'Serverə qoşula bilmədi: $e';
      return false;
    } finally {
      _setLoading(false);
    }
  }

  Future<bool> emergencyStop({String reason = 'Mobil tətbiqdən təcili dayandırma'}) async {
    _setLoading(true);
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/risk/emergency-stop'),
        headers: _headers,
        body: jsonEncode({'reason': reason}),
      );

      if (response.statusCode == 200) {
        await fetchRisk();
        return true;
      }
      _error = 'Təcili dayandırma xətası: ${response.statusCode}';
      return false;
    } catch (e) {
      _error = 'Serverə qoşula bilmədi: $e';
      return false;
    } finally {
      _setLoading(false);
    }
  }

  void _setLoading(bool value) {
    _isLoading = value;
    notifyListeners();
  }

  void clearError() {
    _error = null;
    notifyListeners();
  }
}
