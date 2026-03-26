#!/usr/bin/env python3
"""Test Twitter posting"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from integrations.twitter.twitter_executor import post_to_twitter

# Test content (must be under 280 characters)
content = """The brain inspired the future of AI.

Neural Networks are the technology behind modern artificial intelligence.

#AI #NeuralNetworks #FutureTech #MachineLearning #TechInnovation"""

# Check length
if len(content) > 280:
    print(f"Content too long: {len(content)} characters (max 280)")
    content = content[:277] + "..."  # Truncate if needed

print("Testing Twitter post...")
print(f"Content ({len(content)} chars): {content[:50]}...")
print("-" * 50)

result = post_to_twitter(content)

print("\n" + "=" * 50)
print("RESULT:")
print(f"Success: {result['success']}")
print(f"Message: {result['message']}")
if result.get('error'):
    print(f"Error: {result['error']}")
print("=" * 50)
