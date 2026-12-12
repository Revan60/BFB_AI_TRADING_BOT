import 'package:flutter/material.dart';
import '../providers/app_provider.dart';

class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  final AppProvider provider = AppProvider();

  void _onProviderChanged() {
    if (mounted) {
      setState(() {});
    }
  }

  @override
  void initState() {
    super.initState();
    provider.addListener(_onProviderChanged);
    provider.fetchDashboard();
  }

  @override
  void dispose() {
    provider.removeListener(_onProviderChanged);
    provider.dispose();
    super.dispose();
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
            if (provider.error != null) ...[
              Text(
                provider.error!,
                style: const TextStyle(color: Colors.red, fontWeight: FontWeight.w600),
              ),
              const SizedBox(height: 12),
            ],
            const Text('Umumi Kapital', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 18)),
            const SizedBox(height: 8),
            Text(d != null ? '${d.totalCapital.toStringAsFixed(2)} AZN' : (provider.isLoading ? 'Yüklənir...' : '...')),
            const SizedBox(height: 16),
            const Text('Balans', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 18)),
            const SizedBox(height: 8),
            Text(d != null ? '${d.balance.toStringAsFixed(2)} AZN' : (provider.isLoading ? 'Yüklənir...' : '...')),
            const SizedBox(height: 16),
            const Text('Portfel Dəyəri', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 18)),
            const SizedBox(height: 8),
            Text(d != null ? '${d.portfolioValue.toStringAsFixed(2)} AZN' : (provider.isLoading ? 'Yüklənir...' : '...')),
            const SizedBox(height: 16),
            const Text('Risk locked:', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 18)),
            const SizedBox(height: 8),
            Text(d != null ? '${d.riskLocked ? 'BLOKLANIB' : 'NORMAL'} (${d.drawdownPercent.toStringAsFixed(2)}% drawdown)' : (provider.isLoading ? 'Yüklənir...' : '...')),
          ],
        ),
      ),
    );
  }
}
