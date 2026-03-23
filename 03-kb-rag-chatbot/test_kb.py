#!/usr/bin/env python3
from kb_chatbot import KnowledgeBase

kb = KnowledgeBase()
result = kb.query("How do I reset the VPN gateway?")
print(result)