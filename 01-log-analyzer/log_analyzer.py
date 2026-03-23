#!/usr/bin/env python3
"""
AI-Powered Log Analyzer
Analyzes system and application logs using ML anomaly detection.
All processing is done locally - no data sent to external services.

Usage:
    python log_analyzer.py --log-file /path/to/logfile.log
    python log_analyzer.py --log-file /path/to/logfile.log --real-time
"""

import argparse
import gzip
import json
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


class LogParser:
    """Parse various log formats into structured data."""
    
    # Common log patterns
    PATTERNS = {
        'syslog': r'^(?P<timestamp>\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})\s+(?P<host>\S+)\s+(?P<service>\S+):\s+(?P<message>.*)$',
        'apache': r'^(?P<ip>\S+)\s+-\s+-\s+\[(?P<timestamp>[^\]]+)\]\s+"(?P<method>\S+)\s+(?P<path>\S+)\s+(?P<protocol>[^"]+)"\s+(?P<status>\d+)\s+(?P<size>\S+)',
        'json': r'^(?P<json>\{.*\})$',
        'simple': r'^(?P<timestamp>\d{4}-\d{2}-\d{2}[T\s]\d{2}:\d{2}:\d{2})\s+(?P<level>\w+)\s+(?P<message>.*)$'
    }
    
    def __init__(self, pattern_name: str = 'auto'):
        self.pattern_name = pattern_name
        self.parsed_count = 0
        self.failed_count = 0
        
    def detect_pattern(self, sample_lines: List[str]) -> str:
        """Auto-detect log format from sample lines."""
        if not sample_lines:
            return 'simple'
            
        for pattern_name, pattern in self.PATTERNS.items():
            if pattern_name == 'auto':
                continue
            matches = sum(1 for line in sample_lines if re.match(pattern, line))
            if matches / len(sample_lines) > 0.5:
                return pattern_name
        return 'simple'
    
    def parse_line(self, line: str) -> Optional[Dict]:
        """Parse a single log line."""
        pattern = self.PATTERNS.get(self.pattern_name, self.PATTERNS['simple'])
        match = re.match(pattern, line.strip())
        
        if match:
            data = match.groupdict()
            
            # Handle JSON logs
            if 'json' in data:
                try:
                    json_data = json.loads(data['json'])
                    data.update(json_data)
                    del data['json']
                except json.JSONDecodeError:
                    pass
            
            # Add metadata
            data['_raw'] = line.strip()
            data['_line_num'] = self.parsed_count
            self.parsed_count += 1
            return data
        else:
            self.failed_count += 1
            # Return unstructured data
            return {
                '_raw': line.strip(),
                'message': line.strip(),
                '_line_num': self.parsed_count
            }
    
    def parse_file(self, filepath: str) -> pd.DataFrame:
        """Parse entire log file into DataFrame."""
        # Handle gzipped files
        if filepath.endswith('.gz'):
            opener = lambda: gzip.open(filepath, 'rt', encoding='utf-8', errors='ignore')
        else:
            opener = lambda: open(filepath, 'r', encoding='utf-8', errors='ignore')
        
        entries = []
        with opener() as f:
            lines = f.readlines()
        
        # Auto-detect pattern
        if self.pattern_name == 'auto':
            sample = lines[:100]
            self.pattern_name = self.detect_pattern(sample)
            print(f"[INFO] Detected log format: {self.pattern_name}")
        
        # Parse lines
        for line in lines:
            entry = self.parse_line(line)
            if entry:
                entries.append(entry)
        
        df = pd.DataFrame(entries)
        print(f"[INFO] Parsed {len(df)} log entries ({self.failed_count} unparseable)")
        return df


class FeatureExtractor:
    """Extract features from parsed logs for ML analysis."""
    
    # Common error/severity keywords
    SEVERITY_KEYWORDS = {
        'critical': ['critical', 'fatal', 'emergency', 'alert'],
        'error': ['error', 'failed', 'failure', 'exception'],
        'warning': ['warn', 'warning', 'caution'],
        'info': ['info', 'information', 'notice']
    }
    
    SECURITY_KEYWORDS = [
        'unauthorized', 'authentication', 'login', 'password', 'breach',
        'attack', 'intrusion', 'firewall', 'blocked', 'suspicious'
    ]
    
    def __init__(self):
        self.scaler = StandardScaler()
        
    def extract_features(self, df: pd.DataFrame) -> np.ndarray:
        """Extract numerical features from log DataFrame."""
        features = pd.DataFrame()
        
        # 1. Message length
        if 'message' in df.columns:
            features['msg_length'] = df['message'].astype(str).str.len()
        else:
            features['msg_length'] = df['_raw'].astype(str).str.len()
        
        # 2. Severity scores (weighted keyword counts)
        for severity, keywords in self.SEVERITY_KEYWORDS.items():
            col_name = f'severity_{severity}'
            if 'message' in df.columns:
                text = df['message'].astype(str).str.lower()
            else:
                text = df['_raw'].astype(str).str.lower()
            
            # Count occurrences of keywords
            features[col_name] = text.apply(
                lambda x: sum(x.count(kw) for kw in keywords)
            )
        
        # 3. Security relevance score
        if 'message' in df.columns:
            text = df['message'].astype(str).str.lower()
        else:
            text = df['_raw'].astype(str).str.lower()
        features['security_score'] = text.apply(
            lambda x: sum(x.count(kw) for kw in self.SECURITY_KEYWORDS)
        )
        
        # 4. Hour of day (if timestamp available)
        if 'timestamp' in df.columns:
            try:
                features['hour'] = pd.to_datetime(df['timestamp'], errors='coerce').dt.hour.fillna(0)
            except:
                features['hour'] = 0
        else:
            features['hour'] = 0
        
        # 5. Digit ratio (high digits often indicate IDs/version numbers)
        text_vals = df['_raw'].astype(str)
        features['digit_ratio'] = text_vals.apply(
            lambda x: sum(c.isdigit() for c in x) / max(len(x), 1)
        )
        
        # 6. Special character ratio
        features['special_ratio'] = text_vals.apply(
            lambda x: sum(not c.isalnum() and not c.isspace() for c in x) / max(len(x), 1)
        )
        
        # 7. Word count
        features['word_count'] = text_vals.apply(lambda x: len(x.split()))
        
        # Scale features
        feature_matrix = self.scaler.fit_transform(features)
        return feature_matrix, features.columns.tolist()


class AnomalyDetector:
    """Detect anomalies using Isolation Forest."""
    
    def __init__(self, contamination: float = 0.1, random_state: int = 42):
        self.contamination = contamination
        self.random_state = random_state
        self.model = IsolationForest(
            contamination=contamination,
            random_state=random_state,
            n_estimators=100
        )
        
    def fit_predict(self, X: np.ndarray, df: pd.DataFrame) -> pd.DataFrame:
        """Fit model and return anomalies with scores."""
        # Predict anomalies (-1 for anomaly, 1 for normal)
        predictions = self.model.fit_predict(X)
        
        # Get anomaly scores (more negative = more anomalous)
        scores = self.model.decision_function(X)
        
        # Add results to dataframe
        result_df = df.copy()
        result_df['is_anomaly'] = predictions == -1
        result_df['anomaly_score'] = scores
        
        # Sort by anomaly score (most anomalous first)
        anomalies = result_df[result_df['is_anomaly'] == True].sort_values('anomaly_score')
        
        return result_df, anomalies


class LogAnalyzer:
    """Main log analysis orchestrator."""
    
    def __init__(self, contamination: float = 0.1, pattern: str = 'auto'):
        self.parser = LogParser(pattern_name=pattern)
        self.extractor = FeatureExtractor()
        self.detector = AnomalyDetector(contamination=contamination)
        self.results = []
        
    def analyze(self, filepath: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Run full analysis pipeline."""
        print(f"[INFO] Analyzing log file: {filepath}")
        
        # Step 1: Parse logs
        df = self.parser.parse_file(filepath)
        if df.empty:
            print("[ERROR] No log entries parsed")
            return pd.DataFrame(), pd.DataFrame()
        
        # Step 2: Extract features
        print("[INFO] Extracting features...")
        X, feature_names = self.extractor.extract_features(df)
        print(f"[INFO] Features: {feature_names}")
        
        # Step 3: Detect anomalies
        print("[INFO] Running anomaly detection...")
        result_df, anomalies = self.detector.fit_predict(X, df)
        
        print(f"[INFO] Detected {len(anomalies)} anomalies ({len(anomalies)/len(df)*100:.2f}%)")
        
        return result_df, anomalies
    
    def generate_report(self, anomalies: pd.DataFrame, output_path: str):
        """Generate analysis report."""
        report = {
            'generated_at': datetime.now().isoformat(),
            'total_anomalies': len(anomalies),
            'anomalies': []
        }
        
        for _, row in anomalies.head(20).iterrows():  # Top 20
            anomaly = {
                'score': float(row['anomaly_score']),
                'raw': str(row.get('_raw', row.get('message', 'N/A')))[:200]
            }
            if 'timestamp' in row:
                anomaly['timestamp'] = str(row['timestamp'])
            report['anomalies'].append(anomaly)
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"[INFO] Report saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description='AI-Powered Local Log Analyzer - Privacy-focused log analysis'
    )
    parser.add_argument('--log-file', '-l', required=True, help='Path to log file')
    parser.add_argument('--pattern', '-p', default='auto', 
                       choices=['auto', 'syslog', 'apache', 'json', 'simple'],
                       help='Log format pattern')
    parser.add_argument('--contamination', '-c', type=float, default=0.05,
                       help='Expected anomaly ratio (0.01-0.5)')
    parser.add_argument('--output', '-o', default=None, help='Output CSV file')
    parser.add_argument('--report', '-r', default='anomaly_report.json',
                       help='JSON report output path')
    
    args = parser.parse_args()
    
    # Validate inputs
    if not Path(args.log_file).exists():
        print(f"[ERROR] Log file not found: {args.log_file}")
        sys.exit(1)
    
    if not 0.001 <= args.contamination <= 0.5:
        print("[WARNING] Contamination should be between 0.001 and 0.5")
        args.contamination = 0.05
    
    # Run analysis
    analyzer = LogAnalyzer(contamination=args.contamination, pattern=args.pattern)
    result_df, anomalies = analyzer.analyze(args.log_file)
    
    if not anomalies.empty:
        # Generate report
        analyzer.generate_report(anomalies, args.report)
        
        # Export to CSV
        output_file = args.output or f"anomalies_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        anomalies.to_csv(output_file, index=False)
        print(f"[INFO] Anomalies exported to: {output_file}")
        
        # Show sample
        print("\n=== TOP 5 ANOMALIES ===")
        for i, (_, row) in enumerate(anomalies.head(5).iterrows(), 1):
            raw = str(row.get('_raw', row.get('message', 'N/A')))[:100]
            print(f"{i}. [Score: {row['anomaly_score']:.3f}] {raw}...")
    else:
        print("[INFO] No anomalies detected")


if __name__ == '__main__':
    main()
