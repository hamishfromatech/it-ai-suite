#!/usr/bin/env python3
"""
AI-Powered AIOps Dashboard
Monitors system metrics with AI-powered insights using local LLMs.

Usage:
    python aiops_dashboard.py --dashboard
    python aiops_dashboard.py --collect --ai-insights
    python aiops_dashboard.py --analyze history.json
"""

import argparse
import json
import math
import os
import platform
import shutil
import sys
import time

# Fix Windows console encoding for emoji/unicode
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
from collections import deque
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

import numpy as np

# Optional imports
try:
    from sklearn.ensemble import IsolationForest
    from sklearn.linear_model import LinearRegression
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("[WARNING] scikit-learn not available. Anomaly detection disabled.")

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False


@dataclass
class SystemMetrics:
    """System metrics data structure."""
    timestamp: str
    cpu_percent: float = 0.0
    cpu_count: int = 1
    memory_percent: float = 0.0
    memory_available_gb: float = 0.0
    disk_percent: float = 0.0
    disk_free_gb: float = 0.0
    network_bytes_sent: int = 0
    network_bytes_recv: int = 0
    process_count: int = 0
    load_average: Tuple[float, float, float] = field(default_factory=lambda: (0.0, 0.0, 0.0))
    
    def to_dict(self) -> Dict:
        return {
            'timestamp': self.timestamp,
            'cpu': {
                'percent': self.cpu_percent,
                'count': self.cpu_count
            },
            'memory': {
                'percent': self.memory_percent,
                'available_gb': round(self.memory_available_gb, 2)
            },
            'disk': {
                'percent': self.disk_percent,
                'free_gb': round(self.disk_free_gb, 2)
            },
            'network': {
                'bytes_sent': self.network_bytes_sent,
                'bytes_recv': self.network_bytes_recv
            },
            'processes': self.process_count,
            'load_average': list(self.load_average)
        }


class MetricsCollector:
    """Collect system metrics."""
    
    def __init__(self):
        self._last_net_sent = 0
        self._last_net_recv = 0
        
    def collect(self) -> SystemMetrics:
        """Collect current system metrics."""
        if not PSUTIL_AVAILABLE:
            return SystemMetrics(
                timestamp=datetime.now().isoformat(),
                cpu_percent=0.0,
                memory_percent=0.0,
                disk_percent=0.0
            )
        
        # CPU
        cpu_percent = psutil.cpu_percent(interval=0.1)
        cpu_count = psutil.cpu_count()
        
        # Memory
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        memory_available_gb = memory.available / (1024**3)
        
        # Disk
        disk = psutil.disk_usage('/')
        disk_percent = (disk.used / disk.total) * 100
        disk_free_gb = disk.free / (1024**3)
        
        # Network
        net_io = psutil.net_io_counters()
        net_sent = net_io.bytes_sent - self._last_net_sent
        net_recv = net_io.bytes_recv - self._last_net_recv
        self._last_net_sent = net_io.bytes_sent
        self._last_net_recv = net_io.bytes_recv
        
        # Processes
        process_count = len(psutil.pids())
        
        # Load average
        if hasattr(os, 'getloadavg'):
            load_avg = os.getloadavg()
        else:
            load_avg = (0.0, 0.0, 0.0)
        
        return SystemMetrics(
            timestamp=datetime.now().isoformat(),
            cpu_percent=cpu_percent,
            cpu_count=cpu_count,
            memory_percent=memory_percent,
            memory_available_gb=memory_available_gb,
            disk_percent=disk_percent,
            disk_free_gb=disk_free_gb,
            network_bytes_sent=net_sent,
            network_bytes_recv=net_recv,
            process_count=process_count,
            load_average=load_avg
        )


class TimeSeriesAnalyzer:
    """Analyze time series data for anomalies and trends."""
    
    def __init__(self, contamination: float = 0.05):
        self.contamination = contamination
        if SKLEARN_AVAILABLE:
            self.model = IsolationForest(contamination=contamination, random_state=42)
        else:
            self.model = None
        
    def detect_anomalies(self, values: List[float]) -> List[Tuple[int, float, str]]:
        """Detect anomalies in time series."""
        if not SKLEARN_AVAILABLE or len(values) < 10:
            return []
        
        try:
            # Create feature matrix with history
            X = []
            for i in range(len(values)):
                window_start = max(0, i - 5)
                window = values[window_start:i+1]
                while len(window) < 6:
                    window.insert(0, window[0])
                
                features = [
                    values[i],
                    np.mean(window),
                    np.std(window) if len(window) > 1 else 0,
                    values[i] - values[i-1] if i > 0 else 0,
                    i
                ]
                X.append(features)
            
            X = np.array(X)
            predictions = self.model.fit_predict(X)
            scores = self.model.decision_function(X)
            
            anomalies = []
            for i, (pred, score) in enumerate(zip(predictions, scores)):
                if pred == -1:
                    severity = 'HIGH' if score < -0.6 else 'MEDIUM' if score < -0.4 else 'LOW'
                    anomalies.append((i, values[i], severity))
            
            return anomalies
        except Exception as e:
            print(f"[WARNING] Anomaly detection failed: {e}")
            return []
    
    def forecast(self, values: List[float], periods: int = 4) -> List[float]:
        """Simple linear forecast."""
        if not SKLEARN_AVAILABLE or len(values) < 5:
            return [values[-1]] * periods if values else [0.0] * periods
        
        try:
            n = min(len(values), 20)
            y = values[-n:]
            X = np.arange(len(y)).reshape(-1, 1)
            
            model = LinearRegression()
            model.fit(X, y)
            
            future_X = np.arange(len(y), len(y) + periods).reshape(-1, 1)
            predictions = model.predict(future_X)
            
            return predictions.tolist()
        except Exception as e:
            print(f"[WARNING] Forecasting failed: {e}")
            return [values[-1]] * periods
    
    def calculate_trends(self, values: List[float]) -> Dict[str, float]:
        """Calculate trend metrics."""
        if not SKLEARN_AVAILABLE or len(values) < 2:
            return {'slope': 0.0, 'r2': 0.0}
        
        try:
            X = np.arange(len(values)).reshape(-1, 1)
            model = LinearRegression()
            model.fit(X, values)
            
            return {
                'slope': float(model.coef_[0]),
                'r2': float(model.score(X, values))
            }
        except Exception as e:
            return {'slope': 0.0, 'r2': 0.0}


class AIAnalyzer:
    """AI analysis using local Ollama LLM."""
    
    def __init__(self, model: str = 'gemma3'):
        self.model = model
        self.client = None
        self._check_ollama()
    
    def _check_ollama(self):
        """Check if Ollama is available."""
        try:
            import ollama
            self.client = ollama
        except ImportError:
            self.client = None
    
    def analyze_metrics(self, current: SystemMetrics, 
                       history: List[SystemMetrics],
                       anomalies: List[Dict]) -> str:
        """Generate AI analysis of current system state."""
        if not self.client:
            return "AI analysis unavailable (Ollama not installed)"
        
        avg_cpu = np.mean([m.cpu_percent for m in history[-20:]]) if history else current.cpu_percent
        avg_mem = np.mean([m.memory_percent for m in history[-20:]]) if history else current.memory_percent
        
        prompt = f"""You are an AIOps analyst. Analyze the following system metrics:

Current Metrics:
- CPU: {current.cpu_percent:.1f}% (avg: {avg_cpu:.1f}%)
- Memory: {current.memory_percent:.1f}% (available: {current.memory_available_gb:.1f}GB)
- Disk: {current.disk_percent:.1f}% used
- Processes: {current.process_count}

Anomalies Detected: {len(anomalies)}

Provide: 1) Health status 2) Key insights 3) 3 recommendations.
Be concise (under 150 words). No markdown formatting."""
        
        try:
            response = self.client.chat(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': 'You are a system operations analyst.'},
                    {'role': 'user', 'content': prompt}
                ],
                options={'temperature': 0.3}
            )
            return response['message']['content']
        except Exception as e:
            return f"AI analysis failed: {e}"


class AIOpsDashboard:
    """AIOps Dashboard with AI-powered insights."""
    
    def __init__(self, store_dir: str = './aiops_data'):
        self.store_dir = Path(store_dir)
        self.store_dir.mkdir(parents=True, exist_ok=True)
        
        self.collector = MetricsCollector()
        self.ts_analyzer = TimeSeriesAnalyzer()
        self.ai_analyzer = AIAnalyzer()
        
        self.history: deque = deque(maxlen=1000)
        self.anomalies: List[Dict] = []
        
        self._load_history()
    
    def _load_history(self):
        """Load historical data."""
        today = datetime.now().strftime('%Y-%m-%d')
        history_file = self.store_dir / f'{today}_metrics.json'
        
        if history_file.exists():
            try:
                with open(history_file, 'r') as f:
                    data = json.load(f)
                    for item in data[-500:]:
                        metrics = SystemMetrics(**item)
                        self.history.append(metrics)
                print(f"[INFO] Loaded {len(self.history)} historical metrics")
            except Exception as e:
                print(f"[WARNING] Could not load history: {e}")
    
    def _save_metrics(self, metrics: SystemMetrics):
        """Save metrics to daily file."""
        today = datetime.now().strftime('%Y-%m-%d')
        history_file = self.store_dir / f'{today}_metrics.json'
        
        data = []
        if history_file.exists():
            try:
                with open(history_file, 'r') as f:
                    data = json.load(f)
            except:
                pass
        
        data.append(metrics.to_dict())
        data = data[-2000:]
        
        with open(history_file, 'w') as f:
            json.dump(data, f)
    
    def update(self) -> Tuple[SystemMetrics, List[Dict], str]:
        """Update metrics and run analysis."""
        metrics = self.collector.collect()
        self.history.append(metrics)
        self._save_metrics(metrics)
        
        new_anomalies = []
        if PSUTIL_AVAILABLE and len(self.history) >= 10:
            for metric_name, extractor in [
                ('cpu', lambda m: m.cpu_percent),
                ('memory', lambda m: m.memory_percent),
                ('disk', lambda m: m.disk_percent),
            ]:
                values = [extractor(m) for m in list(self.history)]
                detected = self.ts_analyzer.detect_anomalies(values)
                
                for idx, value, severity in detected[-3:]:
                    if idx == len(values) - 1:
                        anomaly = {
                            'timestamp': metrics.timestamp,
                            'metric': metric_name,
                            'value': value,
                            'severity': severity,
                            'index': len(self.history) - 1
                        }
                        new_anomalies.append(anomaly)
                        self.anomalies.append(anomaly)
        
        self.anomalies = self.anomalies[-50:]
        
        ai_insight = ""
        if len(self.history) % 10 == 0 or new_anomalies:
            ai_insight = self.ai_analyzer.analyze_metrics(
                metrics, list(self.history), new_anomalies
            )
        
        return metrics, new_anomalies, ai_insight
    
    def render_sparkline(self, values: List[float], width: int = 50) -> str:
        """Render ASCII sparkline."""
        if not values:
            return " " * width
        
        blocks = ['▁', '▂', '▃', '▄', '▅', '▆', '▇', '█']
        
        min_val = min(values)
        max_val = max(values)
        if max_val == min_val:
            return '▃' * width
        
        step = max(1, len(values) // width)
        selected = values[::step][-width:]
        
        result = []
        for val in selected:
            normalized = (val - min_val) / (max_val - min_val)
            idx = int(normalized * (len(blocks) - 1))
            result.append(blocks[idx])
        
        return ''.join(result)
    
    def display_dashboard(self, metrics: SystemMetrics, anomalies: List[Dict], ai_insight: str):
        """Display dashboard in terminal."""
        if sys.platform == 'win32':
            os.system('cls')
        else:
            print('\033[2J\033[H', end='')
        
        print("="*70)
        print(f"📊 AI-OPS DASHBOARD{' '*40}{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*70)
        
        print("\n🖥️  SYSTEM METRICS")
        print("-"*70)
        
        cpu_history = [m.cpu_percent for m in list(self.history)]
        cpu_spark = self.render_sparkline(cpu_history[-50:] if len(cpu_history) > 50 else cpu_history, 30)
        cpu_color = '🟢' if metrics.cpu_percent < 70 else '🟡' if metrics.cpu_percent < 90 else '🔴'
        print(f"CPU:    {cpu_color} {metrics.cpu_percent:5.1f}% [{cpu_spark}]")
        
        mem_history = [m.memory_percent for m in list(self.history)]
        mem_spark = self.render_sparkline(mem_history[-50:] if len(mem_history) > 50 else mem_history, 30)
        mem_color = '🟢' if metrics.memory_percent < 70 else '🟡' if metrics.memory_percent < 90 else '🔴'
        print(f"Memory: {mem_color} {metrics.memory_percent:5.1f}% [{mem_spark}] ({metrics.memory_available_gb:.1f}GB free)")
        
        disk_color = '🟢' if metrics.disk_percent < 80 else '🟡' if metrics.disk_percent < 95 else '🔴'
        print(f"Disk:   {disk_color} {metrics.disk_percent:5.1f}% used ({metrics.disk_free_gb:.1f}GB free)")
        
        net_sent_mb = metrics.network_bytes_sent / (1024*1024)
        net_recv_mb = metrics.network_bytes_recv / (1024*1024)
        print(f"Network: ↑{net_sent_mb:6.2f} MB/s  ↓{net_recv_mb:6.2f} MB/s")
        
        print("\n" + "-"*70)
        print(f"⚠️  ANOMALIES (last 24h): {len(self.anomalies)}")
        print("-"*70)
        
        recent_anomalies = [a for a in self.anomalies 
                          if datetime.fromisoformat(a['timestamp']) > datetime.now() - timedelta(hours=24)]
        
        if recent_anomalies:
            for a in recent_anomalies[-5:]:
                severity_color = '🔴' if a['severity'] == 'HIGH' else '🟡' if a['severity'] == 'MEDIUM' else '⚪'
                print(f"  {severity_color} [{a['severity']}] {a['metric'].upper()}: {a['value']:.1f}% at {a['timestamp'][-8:]}")
        else:
            print("  ✓ No anomalies detected")
        
        if len(self.history) >= 20:
            print("\n" + "-"*70)
            print("🔮 FORECAST (next 1 hour)")
            print("-"*70)
            
            cpu_forecast = self.ts_analyzer.forecast(cpu_history[-20:], periods=4)
            mem_forecast = self.ts_analyzer.forecast(mem_history[-20:], periods=4)
            
            print(f"  CPU:  {'→'.join([f'{f:.0f}%' for f in cpu_forecast])}")
            print(f"  MEM:  {'→'.join([f'{f:.0f}%' for f in mem_forecast])}")
        
        if ai_insight:
            print("\n" + "-"*70)
            print("🤖 AI INSIGHTS")
            print("-"*70)
            for line in ai_insight.split('\n'):
                if line.strip():
                    print(f"  {line}")
        
        print("\n" + "="*70)
        print(f" History: {len(self.history)} points | {'Status: HEALTHY ✓' if not anomalies else f'Status: WARNING ({len(anomalies)} new)'} ")
        print("="*70)
        print(" Commands: [Ctrl+C] Stop  [R] Refresh")
    
    def run_dashboard(self, interval: int = 30):
        """Run interactive dashboard."""
        print("[INFO] Starting AIOps Dashboard...")
        print(f"[INFO] Refresh interval: {interval}s")
        print("[INFO] Press Ctrl+C to stop")
        time.sleep(2)
        
        try:
            while True:
                metrics, anomalies, ai_insight = self.update()
                self.display_dashboard(metrics, anomalies, ai_insight)
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\n\n[INFO] Dashboard stopped.")
            print(f"[INFO] Total metrics: {len(self.history)}")
            print(f"[INFO] Total anomalies: {len(self.anomalies)}")


def main():
    parser = argparse.ArgumentParser(
        description='AI-Powered AIOps Dashboard',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --dashboard                 # Start interactive dashboard
  %(prog)s --collect --ai-insights   # Collect with AI analysis
  %(prog)s --analyze metrics.json     # Analyze historical data
        """
    )
    
    parser.add_argument('--dashboard', '-d', action='store_true',
                       help='Start interactive dashboard')
    parser.add_argument('--collect', '-c', action='store_true',
                       help='Collect metrics once')
    parser.add_argument('--analyze', '-a', metavar='FILE',
                       help='Analyze metrics file')
    parser.add_argument('--interval', '-i', type=int, default=30,
                       help='Refresh interval (default: 30)')
    parser.add_argument('--store-dir', '-s', default='./aiops_data',
                       help='Data directory')
    parser.add_argument('--ai-insights', action='store_true',
                       help='Include AI analysis')
    parser.add_argument('--output', '-o', help='Output file')
    
    args = parser.parse_args()
    
    if not PSUTIL_AVAILABLE:
        print("[WARNING] psutil not installed. System metrics unavailable.")
        print("[INFO] Install with: pip install psutil")
    
    dashboard = AIOpsDashboard(store_dir=args.store_dir)
    
    if args.dashboard:
        if not PSUTIL_AVAILABLE:
            print("[ERROR] Cannot start dashboard without psutil")
            sys.exit(1)
        dashboard.run_dashboard(interval=args.interval)
        
    elif args.collect:
        print("[INFO] Collecting metrics...")
        metrics = dashboard.collector.collect()
        
        print("\n" + "="*70)
        print("📊 CURRENT METRICS")
        print("="*70)
        print(f"CPU:    {metrics.cpu_percent:.1f}%")
        print(f"Memory: {metrics.memory_percent:.1f}% ({metrics.memory_available_gb:.1f}GB free)")
        print(f"Disk:   {metrics.disk_percent:.1f}%")
        print(f"Load:   {metrics.load_average[0]:.2f}")
        
        if args.ai_insights and dashboard.ai_analyzer.client:
            insight = dashboard.ai_analyzer.analyze_metrics(metrics, [metrics], [])
            print(f"\nAI: {insight}")
        
        output = args.output or f"metrics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output, 'w') as f:
            json.dump(metrics.to_dict(), f, indent=2)
        print(f"\n[INFO] Saved: {output}")
        
    elif args.analyze:
        path = Path(args.analyze)
        if not path.exists():
            print(f"[ERROR] File not found: {args.analyze}")
            sys.exit(1)
        
        with open(path, 'r') as f:
            data = json.load(f)
        
        metrics_list = [SystemMetrics(**item) for item in data] if isinstance(data, list) else [SystemMetrics(**data)]
        
        print("\n" + "="*70)
        print("📊 ANALYSIS")
        print("="*70)
        
        if metrics_list:
            cpu_values = [m.cpu_percent for m in metrics_list]
            mem_values = [m.memory_percent for m in metrics_list]
            
            print(f"\nCPU: avg={np.mean(cpu_values):.1f}%, peak={np.max(cpu_values):.1f}%")
            print(f"MEM: avg={np.mean(mem_values):.1f}%, peak={np.max(mem_values):.1f}%")
            
            if len(metrics_list) >= 10:
                cpu_trend = dashboard.ts_analyzer.calculate_trends(cpu_values)
                print(f"CPU trend: {cpu_trend['slope']:.3f}")
        
        print("="*70)
        
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
