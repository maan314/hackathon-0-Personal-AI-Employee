#!/usr/bin/env python3
"""Test Facebook posting"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from integrations.facebook.facebook_executor import post_to_facebook

# Test content
content = """The brain inspired the future of AI.

Neural Networks are the technology behind modern artificial intelligence.

#AI #NeuralNetworks #FutureTech #MachineLearning #TechInnovation"""

print("Testing Facebook post...")
print(f"Content: {content[:50]}...")
print("-" * 50)

result = post_to_facebook(content)

print("\n" + "=" * 50)
print("RESULT:")
print(f"Success: {result['success']}")
print(f"Message: {result['message']}")
if result.get('error'):
    print(f"Error: {result['error']}")
print("=" * 50)
