#!/usr/bin/env python3
"""
AI Ticket Triage Chatbot
Automatically categorizes and prioritizes IT support tickets using local LLMs.

Usage:
    python ticket_triage.py --ticket "User password expired"
    python ticket_triage.py --interactive
    python ticket_triage.py --file ticket_desc.txt
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict


@dataclass
class TicketClassification:
    """Structured ticket classification result."""
    category: str
    subcategory: str
    priority: str
    affected_user: str
    affected_systems: List[str]
    key_issue: str
    urgency_indicators: List[str]
    suggested_actions: List[str]
    est_resolution_time: str
    confidence: str = "medium"
    raw_analysis: str = ""


class TicketTriager:
    """AI-powered ticket triage system using local Ollama LLM."""
    
    PRIORITY_LEVELS = ['Critical', 'High', 'Medium', 'Low']
    CATEGORIES = [
        'Network', 'Security', 'Hardware', 'Software', 
        'Email', 'Account Management', 'Infrastructure', 'General'
    ]
    
    def __init__(self, model: str = 'gemma3', temperature: float = 0.3):
        self.model = model
        self.temperature = temperature
        self._ollama_available = self._check_ollama()
        
    def _check_ollama(self) -> bool:
        """Check if Ollama is available."""
        try:
            import ollama
            # Try a simple request
            ollama.list()
            return True
        except Exception:
            print("[WARNING] Ollama not available. Running in stub mode.")
            return False
    
    def _create_triage_prompt(self, ticket_text: str) -> str:
        """Create system prompt for ticket triage."""
        return f"""You are an experienced IT support manager triaging incoming tickets.
Analyze the following support ticket and categorize it.

Ticket:
"{ticket_text}"

Respond ONLY with valid JSON in this exact format:
{{
    "category": "One of: Network, Security, Hardware, Software, Email, Account Management, Infrastructure, General",
    "subcategory": "More specific category (e.g., 'VPN Issues', 'Password Reset', 'Printer Setup')",
    "priority": "Critical, High, Medium, or Low based on urgency, business impact, and scope",
    "affected_user": "Extract username if mentioned, else 'Not specified'",
    "affected_systems": ["list", "of", "systems", "mentioned"],
    "key_issue": "Brief summary of the core problem (1 sentence)",
    "urgency_indicators": ["list indicators like: productivity impact", "security risk", "multiple users affected"],
    "suggested_actions": [
        "First troubleshooting step",
        "Second step if first fails",
        "When to escalate"
    ],
    "est_resolution_time": "Estimated time range (e.g., '10-30 minutes', '1-2 hours')",
    "confidence": "high/medium/low based on clarity of ticket"
}}

Priority Guidelines:
- Critical: System outage, security breach, affects entire organization
- High: Significant productivity impact, VIP user, security concern
- Medium: Standard requests with moderate impact
- Low: Informational, cosmetic, enhancement requests

Respond with JSON only, no additional text."""

    def _parse_llm_response(self, response_text: str) -> Dict[str, Any]:
        """Parse JSON from LLM response."""
        try:
            # Try to extract JSON if wrapped in code blocks
            json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
            if json_match:
                response_text = json_match.group(1)
            
            # Or if wrapped in markdown code blocks
            json_match = re.search(r'```\s*(\{.*?\})\s*```', response_text, re.DOTALL)
            if json_match:
                response_text = json_match.group(1)
            
            # Remove leading/trailing whitespace
            response_text = response_text.strip()
            
            return json.loads(response_text)
        except json.JSONDecodeError as e:
            print(f"[WARNING] Failed to parse JSON: {e}")
            # Return default structure with raw text
            return {
                "category": "General",
                "subcategory": "Analysis Failed",
                "priority": "Medium",
                "affected_user": "Not specified",
                "affected_systems": [],
                "key_issue": "Could not parse ticket",
                "urgency_indicators": ["parsing error"],
                "suggested_actions": ["Please review ticket manually"],
                "est_resolution_time": "Unknown",
                "confidence": "low",
                "raw_analysis": response_text
            }
    
    def _generate_stub_response(self, ticket_text: str) -> Dict[str, Any]:
        """Generate stub response when Ollama is unavailable."""
        ticket_lower = ticket_text.lower()
        
        # Simple keyword-based classification
        if any(kw in ticket_lower for kw in ['password', 'login', 'account', 'user']):
            category = "Account Management"
            subcategory = "Password/Login Issue"
        elif any(kw in ticket_lower for kw in ['vpn', 'network', 'wifi', 'internet', 'connection']):
            category = "Network"
            subcategory = "Connectivity Issue"
        elif any(kw in ticket_lower for kw in ['printer', 'laptop', 'monitor', 'hardware']):
            category = "Hardware"
            subcategory = "Device Issue"
        elif any(kw in ticket_lower for kw in ['virus', 'malware', 'phishing', 'security', 'breach']):
            category = "Security"
            subcategory = "Security Incident"
        elif any(kw in ticket_lower for kw in ['outlook', 'email', 'exchange', 'mail']):
            category = "Email"
            subcategory = "Email Issue"
        elif any(kw in ticket_lower for kw in ['server', 'database', 'backup', 'infrastructure']):
            category = "Infrastructure"
            subcategory = "Infrastructure Issue"
        else:
            category = "General"
            subcategory = "General Support"
        
        # Simple priority detection
        critical_words = ['outage', 'down', 'critical', 'urgent', 'breach', 'attack', 'cannot work']
        high_words = ['important', 'vip', 'deadline', 'stuck', 'blocked']
        
        if any(kw in ticket_lower for kw in critical_words):
            priority = "High"
        elif any(kw in ticket_lower for kw in high_words):
            priority = "Medium-High"
        else:
            priority = "Medium"
        
        return {
            "category": category,
            "subcategory": subcategory,
            "priority": priority,
            "affected_user": "Not specified",
            "affected_systems": [],
            "key_issue": ticket_text[:100] + "..." if len(ticket_text) > 100 else ticket_text,
            "urgency_indicators": ["analysis performed in stub mode"],
            "suggested_actions": [
                "Review ticket details",
                "Contact user if more info needed",
                "Check related systems"
            ],
            "est_resolution_time": "Unknown (stub mode)",
            "confidence": "low (stub mode)"
        }
    
    def analyze_ticket(self, ticket_text: str) -> TicketClassification:
        """Analyze a ticket and return structured classification."""
        ticket_text = ticket_text.strip()
        
        if not ticket_text:
            raise ValueError("Ticket text cannot be empty")
        
        # If Ollama not available, use stub mode
        if not self._ollama_available:
            print("[INFO] Using stub classification (Ollama not available)...")
            result = self._generate_stub_response(ticket_text)
        else:
            # Use Ollama for real AI analysis
            import ollama
            
            prompt = self._create_triage_prompt(ticket_text)
            
            try:
                response = ollama.chat(
                    model=self.model,
                    messages=[
                        {'role': 'system', 'content': 'You are an IT support triage assistant. Respond only with JSON.'},
                        {'role': 'user', 'content': prompt}
                    ],
                    options={'temperature': self.temperature}
                )
                
                result = self._parse_llm_response(response['message']['content'])
                result['raw_analysis'] = response['message']['content']
                
            except Exception as e:
                print(f"[ERROR] Ollama request failed: {e}")
                print("[INFO] Falling back to stub classification...")
                result = self._generate_stub_response(ticket_text)
        
        # Normalize lists
        for key in ['affected_systems', 'urgency_indicators', 'suggested_actions']:
            if key in result and isinstance(result[key], str):
                result[key] = [result[key]]
            elif key not in result:
                result[key] = []
        
        return TicketClassification(**result)
    
    def batch_process(self, tickets: List[str]) -> List[TicketClassification]:
        """Process multiple tickets."""
        results = []
        for i, ticket in enumerate(tickets, 1):
            print(f"[INFO] Processing ticket {i}/{len(tickets)}...")
            result = self.analyze_ticket(ticket)
            results.append(result)
        return results
    
    def suggest_routing(self, classification: TicketClassification) -> Dict[str, Any]:
        """Suggest technician assignment and SLA."""
        routing_rules = {
            'Critical': {'team': 'L3/On-call', 'sla_hours': 1, 'urgency': 'Immediate'},
            'High': {'team': 'L2', 'sla_hours': 4, 'urgency': 'Same day'},
            'Medium': {'team': 'L1', 'sla_hours': 24, 'urgency': 'Next business day'},
            'Low': {'team': 'L1', 'sla_hours': 72, 'urgency': 'Within 3 days'}
        }
        
        priority = classification.priority
        if priority not in routing_rules:
            priority = 'Medium'
        
        routing = routing_rules[priority].copy()
        routing['category'] = classification.category
        routing['subcategory'] = classification.subcategory
        
        # Add specialization hints
        specialization = {
            'Security': 'Security Team',
            'Infrastructure': 'SysAdmin Team',
            'Network': 'Network Team'
        }
        
        if classification.category in specialization:
            routing['specialist_team'] = specialization[classification.category]
        
        return routing


def interactive_mode(triager: TicketTriager):
    """Run interactive ticket triage session."""
    print("\n" + "="*60)
    print("🎫 AI Ticket Triage System")
    print("="*60)
    print("Enter ticket descriptions (type 'quit' to exit):")
    print("-"*60)
    
    while True:
        try:
            print("\nEnter ticket description:")
            lines = []
            while True:
                line = input("  > ")
                if not line and lines:
                    break
                if line.lower() == 'quit':
                    return
                lines.append(line)
            
            ticket_text = '\n'.join(lines)
            if not ticket_text.strip():
                continue
            
            # Analyze
            print("\n[Analyzing...]")
            result = triager.analyze_ticket(ticket_text)
            routing = triager.suggest_routing(result)
            
            # Display results
            print("\n" + "-"*60)
            print("📊 TRIAGE RESULTS")
            print("-"*60)
            print(f"Category:     {result.category} / {result.subcategory}")
            print(f"Priority:     {result.priority}")
            print(f"Confidence:   {result.confidence}")
            print(f"Est. Time:    {result.est_resolution_time}")
            print("-"*40)
            print("🎯 ROUTING")
            print(f"Team:         {routing['team']}")
            print(f"SLA:          {routing['sla_hours']} hours")
            print(f"Urgency:      {routing['urgency']}")
            if 'specialist_team' in routing:
                print(f"Specialist:   {routing['specialist_team']}")
            print("-"*40)
            print("🔍 KEY ISSUE:")
            print(f"  {result.key_issue}")
            print("-"*40)
            print("💡 SUGGESTED ACTIONS:")
            for i, action in enumerate(result.suggested_actions, 1):
                print(f"  {i}. {action}")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"[ERROR] {e}")


def main():
    parser = argparse.ArgumentParser(
        description='AI Ticket Triage Chatbot - Local LLM-powered ticket classification'
    )
    parser.add_argument('--ticket', '-t', help='Ticket description text')
    parser.add_argument('--file', '-f', help='File containing ticket description')
    parser.add_argument('--model', '-m', default='gemma3', 
                       help='Ollama model to use')
    parser.add_argument('--temperature', type=float, default=0.3,
                       help='Temperature for LLM (0.0-1.0)')
    parser.add_argument('--interactive', '-i', action='store_true',
                       help='Run in interactive mode')
    parser.add_argument('--output', '-o', help='Output JSON file')
    parser.add_argument('--batch', '-b', help='Batch process file (one ticket per line)')
    
    args = parser.parse_args()
    
    # Initialize
    triager = TicketTriager(model=args.model, temperature=args.temperature)
    
    # Run based on mode
    if args.interactive:
        interactive_mode(triager)
        
    elif args.file:
        if not Path(args.file).exists():
            print(f"[ERROR] File not found: {args.file}")
            sys.exit(1)
        ticket_text = Path(args.file).read_text(encoding='utf-8')
        result = triager.analyze_ticket(ticket_text)
        
    elif args.batch:
        if not Path(args.batch).exists():
            print(f"[ERROR] Batch file not found: {args.batch}")
            sys.exit(1)
        lines = Path(args.batch).read_text(encoding='utf-8').strip().split('\n')
        results = triager.batch_process(lines)
        print(f"\n[INFO] Processed {len(results)} tickets")
        
        if args.output:
            batch_result = [asdict(r) for r in results]
            with open(args.output, 'w') as f:
                json.dump(batch_result, f, indent=2)
            print(f"[INFO] Results saved to: {args.output}")
            
    elif args.ticket:
        result = triager.analyze_ticket(args.ticket)
        
        # Print formatted results
        print("\n" + "="*60)
        print("🎫 TICKET TRIAGE RESULTS")
        print("="*60)
        print(f"\nCategory:   {result.category}")
        print(f"Type:       {result.subcategory}")
        print(f"Priority:   {result.priority}")
        print(f"Confidence: {result.confidence}")
        
        print(f"\nKey Issue:\n  {result.key_issue}")
        
        print("\nSuggested Actions:")
        for i, action in enumerate(result.suggested_actions, 1):
            print(f"  {i}. {action}")
        
        print(f"\nEst. Resolution: {result.est_resolution_time}")
        
        # Save if requested
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(asdict(result), f, indent=2)
            print(f"\n[INFO] Full results saved to: {args.output}")
            
    else:
        parser.print_help()
        print("\nExample usage:")
        print('  python ticket_triage.py -t "User cannot connect to VPN"')
        print('  python ticket_triage.py --interactive')
        print('  python ticket_triage.py -f ticket.txt -o result.json')


if __name__ == '__main__':
    main()
