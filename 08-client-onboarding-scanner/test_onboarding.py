#!/usr/bin/env python3
from onboarding_scanner import OnboardingScanner

scanner = OnboardingScanner()
profile = scanner.scan("Test Client", "127.0.0.1")
scanner.display_summary(profile)