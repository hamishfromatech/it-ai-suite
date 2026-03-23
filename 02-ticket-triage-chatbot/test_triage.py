#!/usr/bin/env python3
from ticket_triage import TicketTriager

t = TicketTriager()
result = t.analyze_ticket('VPN connection issue')
print(result)