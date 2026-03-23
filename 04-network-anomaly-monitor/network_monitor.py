#!/usr/bin/env python3
"""
AI-Powered Network Anomaly Monitor
Detects unusual network activity using ML (Isolation Forest).

Usage:
    python network_monitor.py --target 192.168.1.0/24 --baseline
    python network_monitor.py --target 192.168.1.0/24 --monitor
    python network_monitor.py --target 192.168.1.0/24 --check-anomalies

Requirements:
    - nmap must be installed: https://nmap.org/download.html
    - python-nmap: pip install python-nmap
"""

import argparse
import json
import smtplib
import subprocess
import sys
import time
from dataclasses import dataclass, asdict
from datetime import datetime
from email.mime.text import MIMEText
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

try:
    import nmap
except ImportError:
    print("[ERROR] python-nmap not installed. Install with: pip install python-nmap")
    print("[INFO] Also ensure nmap is installed on your system:")
    print("  - Windows: https://nmap.org/download.html")
    print("  - Linux: sudo apt-get install nmap")
    print("  - macOS: brew install nmap")
    sys.exit(1)


@dataclass
class HostFingerprint:
    """Network fingerprint for anomaly detection."""
    ip: str
    hostname: str = ""
    status: str = "down"
    # Port counts by category
    total_open_ports: int = 0
    web_ports: int = 0  # 80, 443, 8080, 8443
    remote_access: int = 0  # 22, 3389, 5900, 5985
    database_ports: int = 0  # 3306, 5432, 1433, 27017
    mail_ports: int = 0  # 25, 110, 143, 587, 993
    file_transfer: int = 0  # 21, 69, 445
    management_ports: int = 0  # 161, 162, 9100
    other_ports: int = 0
    # Service details
    open_ports: List[int] = None
    services: List[str] = None
    # Metadata
    first_seen: str = ""
    last_seen: str = ""
    appearance_count: int = 0
    
    def __post_init__(self):
        if self.open_ports is None:
            self.open_ports = []
        if self.services is None:
            self.services = []


class NetworkScanner:
    """Scan networks and extract host fingerprints."""
    
    # Port categories for feature extraction
    WEB_PORTS = {80, 443, 8080, 8443, 8000, 8888}
    REMOTE_ACCESS_PORTS = {22, 23, 3389, 5900, 5985, 5986}
    DATABASE_PORTS = {3306, 5432, 1433, 1521, 27017, 6379, 9200}
    MAIL_PORTS = {25, 110, 143, 465, 587, 993, 995}
    FILE_TRANSFER_PORTS = {20, 21, 69, 445, 2049}
    MANAGEMENT_PORTS = {161, 162, 9100, 9101, 9102, 9103}
    
    def __init__(self):
        self.scanner = nmap.PortScanner()
        
    def scan(self, target: str, ports: Optional[str] = None, 
             arguments: str = "-sV --open") -> Dict[str, HostFingerprint]:
        """Scan network and return host fingerprints."""
        print(f"[INFO] Scanning {target}...")
        
        try:
            if ports:
                self.scanner.scan(target, ports=ports, arguments=arguments)
            else:
                self.scanner.scan(target, arguments=arguments)
        except nmap.PortScannerError as e:
            print(f"[ERROR] Nmap scan failed: {e}")
            print("[INFO] Ensure nmap is installed: https://nmap.org/download.html")
            return {}
        
        fingerprints = {}
        
        for host in self.scanner.all_hosts():
            fp = self._extract_fingerprint(host)
            if fp:
                fingerprints[host] = fp
        
        print(f"[INFO] Found {len(fingerprints)} hosts")
        return fingerprints
    
    def _extract_fingerprint(self, host_ip: str) -> Optional[HostFingerprint]:
        """Extract fingerprint from scan results."""
        host_info = self.scanner[host_ip]
        
        # Skip hosts that are down
        if host_info['status']['state'] != 'up':
            return HostFingerprint(
                ip=host_ip,
                status='down',
                last_seen=datetime.now().isoformat()
            )
        
        fp = HostFingerprint(
            ip=host_ip,
            hostname=host_info.get('hostnames', [{}])[0].get('name', ''),
            status='up',
            open_ports=[],
            services=[],
            last_seen=datetime.now().isoformat()
        )
        
        # Extract port information
        if 'tcp' in host_info:
            for port, port_info in host_info['tcp'].items():
                if port_info['state'] == 'open':
                    fp.open_ports.append(port)
                    fp.total_open_ports += 1
                    
                    # Categorize ports
                    if port in self.WEB_PORTS:
                        fp.web_ports += 1
                        fp.services.append('web')
                    elif port in self.REMOTE_ACCESS_PORTS:
                        fp.remote_access += 1
                        fp.services.append('remote_access')
                    elif port in self.DATABASE_PORTS:
                        fp.database_ports += 1
                        fp.services.append('database')
                    elif port in self.MAIL_PORTS:
                        fp.mail_ports += 1
                        fp.services.append('mail')
                    elif port in self.FILE_TRANSFER_PORTS:
                        fp.file_transfer += 1
                        fp.services.append('file_transfer')
                    elif port in self.MANAGEMENT_PORTS:
                        fp.management_ports += 1
                        fp.services.append('management')
                    else:
                        fp.other_ports += 1
                        
                    # Add service name
                    service_name = port_info.get('name', 'unknown')
                    if service_name not in fp.services:
                        fp.services.append(service_name)
        
        return fp


class AnomalyDetector:
    """Detect network anomalies using Isolation Forest."""
    
    def __init__(self, contamination: float = 0.05):
        self.contamination = contamination
        self.scaler = StandardScaler()
        self.model = IsolationForest(
            contamination=contamination,
            random_state=42,
            n_estimators=100
        )
        self.baseline_data: Optional[pd.DataFrame] = None
        self.is_trained = False
    
    def _extract_features(self, fingerprints: Dict[str, HostFingerprint]) -> pd.DataFrame:
        """Convert fingerprints to feature matrix."""
        rows = []
        for ip, fp in fingerprints.items():
            row = {
                'ip': ip,
                'total_open': fp.total_open_ports,
                'web': fp.web_ports,
                'remote': fp.remote_access,
                'database': fp.database_ports,
                'mail': fp.mail_ports,
                'file_transfer': fp.file_transfer,
                'management': fp.management_ports,
                'other': fp.other_ports,
                'services_count': len(set(fp.services)),
                'has_web': 1 if fp.web_ports > 0 else 0,
                'has_remote': 1 if fp.remote_access > 0 else 0,
                'has_database': 1 if fp.database_ports > 0 else 0,
            }
            rows.append(row)
        
        return pd.DataFrame(rows)
    
    def create_baseline(self, fingerprints_list: List[Dict[str, HostFingerprint]]):
        """Create baseline from multiple scans."""
        print(f"[INFO] Building baseline from {len(fingerprints_list)} scans...")
        
        # Combine all fingerprints
        all_fingerprints = {}
        for scan in fingerprints_list:
            for ip, fp in scan.items():
                if ip in all_fingerprints:
                    # Update appearance count
                    all_fingerprints[ip].appearance_count += 1
                else:
                    fp.first_seen = fp.last_seen
                    fp.appearance_count = 1
                    all_fingerprints[ip] = fp
        
        # Extract features
        features_df = self._extract_features(all_fingerprints)
        
        # Train model
        feature_cols = [c for c in features_df.columns if c != 'ip']
        X = features_df[feature_cols].values
        X_scaled = self.scaler.fit_transform(X)
        
        self.model.fit(X_scaled)
        self.baseline_data = features_df
        self.is_trained = True
        
        print(f"[INFO] Baseline created with {len(all_fingerprints)} unique hosts")
        return all_fingerprints
    
    def detect_anomalies(self, fingerprints: Dict[str, HostFingerprint], 
                        threshold: float = -0.5) -> List[Dict]:
        """Detect anomalies in current scan vs baseline."""
        if not self.is_trained:
            print("[WARNING] No baseline trained. Run create_baseline() first.")
            return []
        
        # Extract features
        features_df = self._extract_features(fingerprints)
        
        # Predict anomalies
        feature_cols = [c for c in features_df.columns if c != 'ip']
        X = features_df[feature_cols].values
        X_scaled = self.scaler.transform(X)
        
        predictions = self.model.predict(X_scaled)
        scores = self.model.decision_function(X_scaled)
        
        features_df['anomaly_score'] = scores
        features_df['is_anomaly'] = predictions == -1
        
        # Find anomalies
        anomalies = features_df[
            (features_df['is_anomaly'] == True) | 
            (features_df['anomaly_score'] < threshold)
        ]
        
        anomaly_list = []
        for _, row in anomalies.iterrows():
            ip = row['ip']
            fp = fingerprints.get(ip)
            
            # Check if this is a new host
            is_new = self.baseline_data is not None and ip not in self.baseline_data['ip'].values
            
            # Check if baseline host has changed
            changes = []
            if not is_new and self.baseline_data is not None:
                baseline_row = self.baseline_data[self.baseline_data['ip'] == ip].iloc[0] if len(self.baseline_data[self.baseline_data['ip'] == ip]) > 0 else None
                if baseline_row is not None:
                    if row['total_open'] > baseline_row['total_open']:
                        changes.append(f"New ports opened (+{row['total_open'] - baseline_row['total_open']})")
                    elif row['total_open'] < baseline_row['total_open']:
                        changes.append(f"Ports closed ({baseline_row['total_open'] - row['total_open']})")
            
            anomaly_info = {
                'ip': ip,
                'hostname': fp.hostname if fp else '',
                'anomaly_score': float(row['anomaly_score']),
                'is_new_host': is_new,
                'open_ports': fp.open_ports if fp else [],
                'services': fp.services if fp else [],
                'risk_level': 'Critical' if row['anomaly_score'] < -0.7 else 
                             'High' if row['anomaly_score'] < -0.5 else 'Medium',
                'changes': changes,
                'timestamp': datetime.now().isoformat()
            }
            anomaly_list.append(anomaly_info)
        
        # Check for missing hosts
        if self.baseline_data is not None:
            current_ips = set(fingerprints.keys())
            baseline_ips = set(self.baseline_data['ip'].values)
            missing = baseline_ips - current_ips
            
            for ip in missing:
                anomaly_list.append({
                    'ip': ip,
                    'anomaly_score': -0.5,
                    'is_new_host': False,
                    'risk_level': 'Medium',
                    'changes': ['Host is offline (expected to be online)'],
                    'timestamp': datetime.now().isoformat()
                })
        
        return sorted(anomaly_list, key=lambda x: x['anomaly_score'])


class AlertManager:
    """Manage alerts and notifications."""
    
    def __init__(self, config: Dict):
        self.config = config
    
    def send_alert(self, anomalies: List[Dict], title: str = "Network Anomaly Detected"):
        """Send alerts via configured channels."""
        if not anomalies:
            return
        
        # Console output
        self._console_alert(anomalies, title)
        
        # Slack alert
        if self.config.get('slack', {}).get('enabled'):
            self._slack_alert(anomalies, title)
        
        # Email alert
        if self.config.get('email', {}).get('enabled'):
            self._email_alert(anomalies, title)
    
    def _console_alert(self, anomalies: List[Dict], title: str):
        """Print alert to console."""
        print("\n" + "="*60)
        print(f"🚨 {title}")
        print("="*60)
        
        for i, anomaly in enumerate(anomalies[:10], 1):  # Show top 10
            print(f"\n[{i}] IP: {anomaly['ip']}")
            print(f"    Risk Level: {anomaly['risk_level']}")
            print(f"    Anomaly Score: {anomaly['anomaly_score']:.3f}")
            
            if anomaly.get('is_new_host'):
                print(f"    Status: NEW DEVICE DETECTED")
            
            if anomaly.get('changes'):
                print(f"    Changes: {'; '.join(anomaly['changes'])}")
            
            if anomaly.get('open_ports'):
                ports = ', '.join(map(str, anomaly['open_ports'][:10]))
                if len(anomaly['open_ports']) > 10:
                    ports += f" (+{len(anomaly['open_ports']) - 10} more)"
                print(f"    Open Ports: {ports}")
            
            if anomaly.get('services'):
                services = ', '.join(anomaly['services'][:5])
                print(f"    Services: {services}")
        
        if len(anomalies) > 10:
            print(f"\n... and {len(anomalies) - 10} more anomalies")
        
        print("="*60)
    
    def _slack_alert(self, anomalies: List[Dict], title: str):
        """Send Slack webhook alert."""
        try:
            import requests
            
            webhook_url = self.config['slack']['webhook_url']
            
            # Build message
            blocks = [
                {
                    "type": "header",
                    "text": {
                        "type": "plain_text",
                        "text": f"🚨 {title}"
                    }
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*{len(anomalies)} anomalies* detected in network scan at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                    }
                }
            ]
            
            # Add top 5 anomalies
            for anomaly in anomalies[:5]:
                text = f"*IP:* {anomaly['ip']}\n"
                text += f"*Risk:* {anomaly['risk_level']} (Score: {anomaly['anomaly_score']:.3f})\n"
                text += f"*Open Ports:* {', '.join(map(str, anomaly.get('open_ports', [])[:5]))}"
                
                blocks.append({
                    "type": "section",
                    "text": {"type": "mrkdwn", "text": text}
                })
            
            requests.post(webhook_url, json={"blocks": blocks})
            print("[INFO] Slack alert sent")
            
        except Exception as e:
            print(f"[ERROR] Failed to send Slack alert: {e}")
    
    def _email_alert(self, anomalies: List[Dict], title: str):
        """Send email alert."""
        try:
            email_config = self.config['email']
            
            # Build HTML email
            html = f"""
            <html>
            <body>
                <h2>🚨 {title}</h2>
                <p>{len(anomalies)} anomalies detected at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <table border="1" cellpadding="5" cellspacing="0">
                    <tr><th>IP</th><th>Risk</th><th>Score</th><th>Status</th><th>Open Ports</th></tr>
            """
            
            for anomaly in anomalies:
                status = "NEW" if anomaly.get('is_new_host') else "CHANGED" if anomaly.get('changes') else "ANOMALY"
                ports = ', '.join(map(str, anomaly.get('open_ports', [])[:5]))
                
                html += f"""
                    <tr>
                        <td>{anomaly['ip']}</td>
                        <td>{anomaly['risk_level']}</td>
                        <td>{anomaly['anomaly_score']:.3f}</td>
                        <td>{status}</td>
                        <td>{ports}</td>
                    </tr>
                """
            
            html += "</table></body></html>"
            
            # Send email
            msg = MIMEText(html, 'html')
            msg['Subject'] = f"Network Alert: {title}"
            msg['From'] = email_config['from_addr']
            msg['To'] = ', '.join(email_config['to_addrs'])
            
            with smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port']) as server:
                server.starttls()
                server.login(email_config['username'], email_config['password'])
                server.send_message(msg)
            
            print("[INFO] Email alert sent")
            
        except Exception as e:
            print(f"[ERROR] Failed to send email alert: {e}")


def load_config(config_path: str = "config.yaml") -> Dict:
    """Load configuration from file."""
    if Path(config_path).exists():
        import yaml
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    return {}


def save_baseline(fingerprints: Dict, filepath: str):
    """Save baseline to JSON."""
    data = {ip: asdict(fp) for ip, fp in fingerprints.items()}
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2, default=str)
    print(f"[INFO] Baseline saved to {filepath}")


def load_baseline(filepath: str) -> Dict[str, HostFingerprint]:
    """Load baseline from JSON."""
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    fingerprints = {}
    for ip, fp_data in data.items():
        # Reconstruct fingerprint
        fp_data.pop('open_ports', None)
        fp_data.pop('services', None)
        fingerprints[ip] = HostFingerprint(**fp_data)
    
    return fingerprints


def main():
    parser = argparse.ArgumentParser(
        description='AI-Powered Network Anomaly Monitor using ML', 
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --target 192.168.1.0/24 --baseline
  %(prog)s --target 192.168.1.0/24 --monitor --interval 300
  %(prog)s --target 192.168.1.0/24 --check-anomalies --baseline-file baseline.json
        """
    )
    
    parser.add_argument('--target', '-t', required=True,
                       help='Target IP range to scan (e.g., 192.168.1.0/24)')
    parser.add_argument('--ports', default="常见端口",
                       help='Ports to scan (default: common ports)'
                             ' e.g., "22,80,443,3389" or "22-1000"')
    parser.add_argument('--config', default='config.yaml',
                       help='Configuration file')
    
    # Mode options
    parser.add_argument('--baseline', action='store_true',
                       help='Create initial baseline from scan')
    parser.add_argument('--check-anomalies', action='store_true',
                       help='Check current scan against baseline')
    parser.add_argument('--monitor', action='store_true',
                       help='Continuous monitoring mode')
    
    # File options
    parser.add_argument('--baseline-file', default='baseline.json',
                       help='Baseline file path')
    parser.add_argument('--output', '-o',
                       help='Output file for results')
    
    # Monitoring options
    parser.add_argument('--interval', type=int, default=300,
                       help='Scan interval in seconds (default: 300)')
    parser.add_argument('--threshold', type=float, default=-0.5,
                       help='Anomaly detection threshold (default: -0.5)')
    
    args = parser.parse_args()
    
    # Load config
    config = load_config(args.config)
    
    # Initialize components
    scanner = NetworkScanner()
    detector = AnomalyDetector()
    alert_manager = AlertManager(config.get('alerts', {}))
    
    # Execute based on mode
    if args.baseline:
        print("\n" + "="*60)
        print("📊 CREATING NETWORK BASELINE")
        print("="*60)
        
        # Single scan for baseline
        fingerprints = scanner.scan(args.target, args.ports)
        save_baseline(fingerprints, args.baseline_file)
        
        print("\n" + "="*60)
        print("✓ Baseline created successfully!")
        print(f"  Total hosts detected: {len(fingerprints)}")
        print(f"  Baseline file: {args.baseline_file}")
        print("="*60)
    
    elif args.check_anomalies:
        print("\n" + "="*60)
        print("🔍 CHECKING FOR ANOMALIES")
        print("="*60)
        
        # Load baseline
        if not Path(args.baseline_file).exists():
            print(f"[ERROR] Baseline file not found: {args.baseline_file}")
            print("[INFO] Create baseline first with: --baseline")
            sys.exit(1)
        
        baseline = load_baseline(args.baseline_file)
        
        # Train detector on baseline
        detector.create_baseline([baseline])
        
        # Current scan
        fingerprints = scanner.scan(args.target, args.ports)
        
        # Detect anomalies
        anomalies = detector.detect_anomalies(fingerprints, args.threshold)
        
        # Report
        if anomalies:
            alert_manager.send_alert(anomalies, "Network Anomalies Detected")
        else:
            print("[✓] No anomalies detected - network is healthy")
        
        # Save results
        if args.output:
            result = {
                'timestamp': datetime.now().isoformat(),
                'target': args.target,
                'total_hosts': len(fingerprints),
                'anomalies_count': len(anomalies),
                'anomalies': anomalies
            }
            with open(args.output, 'w') as f:
                json.dump(result, f, indent=2)
            print(f"[INFO] Results saved to {args.output}")
    
    elif args.monitor:
        print("\n" + "="*60)
        print("🌐 NETWORK MONITORING MODE")
        print(f"  Target: {args.target}")
        print(f"  Interval: {args.interval} seconds")
        print("  Press Ctrl+C to stop")
        print("="*60)
        
        # Load or create baseline
        if Path(args.baseline_file).exists():
            baseline = load_baseline(args.baseline_file)
            detector.create_baseline([baseline])
            print("[INFO] Loaded existing baseline")
        else:
            print("[INFO] Creating baseline from first scan...")
            fingerprints = scanner.scan(args.target, args.ports)
            save_baseline(fingerprints, args.baseline_file)
            detector.create_baseline([fingerprints])
        
        # Monitoring loop
        scan_count = 0
        try:
            while True:
                scan_count += 1
                print(f"\n[SCAN #{scan_count}] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                
                # Scan
                fingerprints = scanner.scan(args.target, args.ports)
                
                # Detect anomalies
                anomalies = detector.detect_anomalies(fingerprints, args.threshold)
                
                if anomalies:
                    alert_manager.send_alert(anomalies, f"Network Anomaly Scan #{scan_count}")
                else:
                    print("[✓] No anomalies detected")
                
                # Wait for next scan
                print(f"[INFO] Next scan in {args.interval} seconds...")
                time.sleep(args.interval)
                
        except KeyboardInterrupt:
            print("\n\n[MONITOR STOPPED]")
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
