import 'package:flutter/material.dart';
import '../models/dashboard_model.dart';
import '../providers/app_provider.dart';

class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  final AppProvider provider = AppProvider();

  @override
  void initState() {
    super.initState();
    provider.fetchDashboard();
  }

  @override
  Widget build(BuildContext context) {
    final d = provider.dashboard;
    return Scaffold(
      appBar: AppBar(title: const Text('BFB AI — Dashboard')),
      body: RefreshIndicator(
        onRefresh: () async => provider.fetchDashboard(),
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            const Text('Umumi Kapital', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 18)),
            const SizedBox(height: 8),
            Text(d != null ? d.totalCapital.toStringAsFixed(2) : '...'),
            const SizedBox(height: 16),
            const Text('Balans', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 18)),
            const SizedBox(height: 8),
            Text(d != null ? d.balance.toStringAsFixed(2) : '...'),
            const SizedBox(height: 16),
            const Text('Portfel Dəyəri', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 18)),
            const SizedBox(height: 8),
            Text(d != null ? d.portfolioValue.toStringAsFixed(2) : '...'),
            const SizedBox(height: 16),
            const Text('Risk locked:', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 18)),
            const SizedBox(height: 8),
            Text(d != null ? '${d.riskLocked ? 'BLOKBLANAB' : 'NORMAL'} (${d.drawdownPercent.toStringAsFixed(2)}% drawdown)' : '...'),
          ],
        ),
      ),
    );
  }
}
