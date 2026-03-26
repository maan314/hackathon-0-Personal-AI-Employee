#!/usr/bin/env python3
"""Test Instagram posting"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from integrations.instagram.instagram_executor import post_to_instagram

# Test content
caption = """The brain inspired the future of AI.

Neural Networks are the technology behind modern artificial intelligence.

#AI #NeuralNetworks #FutureTech #MachineLearning #TechInnovation"""

image_path = "AI_Employee_Vault/Generated_Images/instagram_post_1773572383.png"

print("Testing Instagram post...")
print(f"Caption: {caption[:50]}...")
print(f"Image: {image_path}")
print("-" * 50)

result = post_to_instagram(caption, image_path)

print("\n" + "=" * 50)
print("RESULT:")
print(f"Success: {result['success']}")
print(f"Message: {result['message']}")
if result.get('error'):
    print(f"Error: {result['error']}")
print("=" * 50)
