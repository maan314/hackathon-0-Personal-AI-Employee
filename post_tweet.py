#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')

from integrations.twitter.twitter_executor import post_to_twitter

content = "AI amplifies human potential. The future isn't AI vs humans—it's AI with humans. 🤖🤝"
result = post_to_twitter(content)
print(f"\nResult: {result}")
