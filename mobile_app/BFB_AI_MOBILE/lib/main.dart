import 'package:flutter/material.dart';
import 'screens/dashboard_screen.dart';

void main() {
  runApp(
    const MaterialApp(
      title: 'BFB AI Mobile',
      theme: ThemeData(useMaterial3: true),
      home: DashboardScreen(),
    ),
  );
}
