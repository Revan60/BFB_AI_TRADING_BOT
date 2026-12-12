import 'package:flutter/material.dart';
import '../models/risk_status.dart';
import '../providers/app_provider.dart';

class RiskScreen extends StatefulWidget {
  const RiskScreen({super.key});

  @override
  State<RiskScreen> createState() => _RiskScreenState();
}

class _RiskScreenState extends State<RiskScreen> {
  final AppProvider provider = AppProvider();

  @override
  void initState() {
    super.initState();
    provider.fetchRisk();
  }

  @override
  Widget build(BuildContext context) {
    final rs = provider.riskStatus;
    final isLocked = rs?.riskLocked ?? false;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Risk İdarəetməsi'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: provider.fetchRisk,
          ),
        ],
      ),
      body: RefreshIndicator(
        onRefresh: () async => provider.fetchRisk(),
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            Card(
              color: isLocked ? Colors.red.shade50 : Colors.green.shade50,
              child: ListTile(
                leading: Icon(
                  isLocked ? Icons.lock : Icons.lock_open,
                  color: isLocked ? Colors.red : Colors.green,
                  size: 48,
                ),
                title: Text(
                  isLocked ? 'Risk Kilidi AÇIQ' : 'Risk Normal',
                  style: const TextStyle(fontWeight: FontWeight.bold),
                ),
                subtitle: Text(
                  isLocked
                      ? 'Yeni alışlar bloklanıb. Kilidi açmaq üçün təsdiq lazımdır.'
                      : 'Bütün limitlər normal işləyir.',
                  style: const TextStyle(color: Colors.grey),
                ),
              ),
            ),
            const SizedBox(height: 16),
            if (rs != null) ...[
              ListTile(title: const Text('Umumi Kapital'), subtitle: Text(rs.totalCapital.toStringAsFixed(2))),
              ListTile(title: const Text('Pik Kapital (HWM)'), subtitle: Text(rs.highWaterMark.toStringAsFixed(2))),
              ListTile(title: const Text('Drawdown Limit'), subtitle: Text(rs.drawdownLimit.toStringAsFixed(2))),
              ListTile(title: const Text('Cari Drawdown'), subtitle: Text('${rs.drawdownPercent.toStringAsFixed(2)}%')),
              ListTile(title: const Text('Maks Drawdown'), subtitle: Text('${(rs.maxDrawdown * 100).toStringAsFixed(2)}%')),
              ListTile(title: const Text('Risk Faizi'), subtitle: Text('${rs.riskPercent.toStringAsFixed(1)}%')),
              ListTile(title: const Text('Maks Mövqe Ölçüsü'), subtitle: Text(rs.maxPositionSize.toStringAsFixed(2))),
            ],
            const SizedBox(height: 24),
            const Text('Ətraflı funksiya əməliyyatı aşağıdakı düymə ilə icra edilir:', style: TextStyle(fontStyle: FontStyle.italic)),
            ElevatedButton(
              onPressed: () {
                // Təcili dayandırma və kilid açma funksionallığı burada yerinə yetirilir
                ScaffoldMessenger.of(context).showSnackBar(
                  const SnackBar(content: Text('Əlavə funksionallıq immin implementation')),
                );
              },
              child: const Text('Əlavə Seçeneklər'),
            ),
          ],
        ),
      ),
    );
  }
}
