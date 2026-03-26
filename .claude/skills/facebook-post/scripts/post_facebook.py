#!/usr/bin/env python3
"""
Facebook Post Skill Script
Posts content to Facebook
"""

import os
import sys
import json

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
sys.path.insert(0, project_root)

from integrations.facebook.facebook_executor import post_to_facebook


def main():
    """Main execution"""
    if len(sys.argv) < 2:
        print(json.dumps({
            'success': False,
            'error': 'No content provided',
            'usage': 'python post_facebook.py "Your post content"'
        }))
        sys.exit(1)

    content = sys.argv[1]

    # Post to Facebook
    result = post_to_facebook(content)

    # Output result as JSON
    print(json.dumps(result, indent=2))

    sys.exit(0 if result['success'] else 1)


if __name__ == '__main__':
    main()
