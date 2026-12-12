import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import '../models/portfolio_position.dart';
import '../models/dashboard_model.dart';
import '../providers/app_provider.dart';
import '../services/api_service.dart';

class PortfolioScreen extends StatefulWidget {
  final ApiService api;
  final AppProvider provider;

  const PortfolioScreen({super.key, required this.api, required this.provider});

  @override
  State<PortfolioScreen> createState() => _PortfolioScreenState();
}

class _PortfolioScreenState extends State<PortfolioScreen> {
  final NumberFormat _currency = NumberFormat.currency(locale: 'az_AZ', symbol: 'AZN');

  @override
  void initState() {
    super.initState();
    widget.provider.fetchPositions();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Portfel'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: widget.provider.fetchPositions,
          ),
        ],
      ),
      body: RefreshIndicator(
        onRefresh: () async => widget.provider.fetchPositions(),
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            Card(
              child: ListTile(
                leading: const Icon(Icons.attach_money, color: Colors.green),
                title: const Text('Portfel Cəm Dəyəri',
                    style: TextStyle(fontWeight: FontWeight.bold)),
                trailing: Text(_currency.format(
                  widget.provider.dashboard?.portfolioValue ?? 0,
                ),
                    style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 18)),
              ),
            ),
            const SizedBox(height: 16),
            const Text('Açılmış Mövqələr',
                style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
            const SizedBox(height: 8),
            if (widget.provider.positions.isEmpty)
              const Card(
                child: Padding(
                  padding: EdgeInsets.all(24),
                  child: Center(child: Text('Heç bir açıq mövqə yoxdur')),
                ),
              )
            else
              ...widget.provider.positions.map((p) => Card(
                    child: ListTile(
                      leading: CircleAvatar(
                        child: Text(p.symbol.isNotEmpty ? p.symbol[0] : '?'),
                      ),
                      title: Text(p.symbol,
                          style: const TextStyle(fontWeight: FontWeight.bold)),
                      subtitle: Text(
                          '${p.quantity} ədəd, orta qiymət: ${_currency.format(p.averagePrice)}'),
                      trailing: Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        crossAxisAlignment: CrossAxisAlignment.end,
                        children: [
                          Text(_currency.format(p.marketValue),
                              style: const TextStyle(fontWeight: FontWeight.bold)),
                          Text(
                            '${p.unrealizedPnl.toStringAsFixed(2)} AZN',
                            style: TextStyle(
                              color: p.unrealizedPnl >= 0 ? Colors.green : Colors.red,
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                        ],
                      ),
                    ),
                  )),
          ],
        ),
      ),
    );
  }
}
