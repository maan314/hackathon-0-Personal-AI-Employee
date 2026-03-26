#!/usr/bin/env python3
"""
CEO Briefing Skill Script
Generates weekly business and accounting audit
"""

import os
import sys
import json

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
sys.path.insert(0, project_root)

from audit.ceo_briefing_generator import generate_weekly_briefing


def main():
    """Main execution"""
    try:
        print("Generating CEO Weekly Briefing...\n")

        # Generate briefing
        filepath = generate_weekly_briefing()

        result = {
            'success': True,
            'message': 'CEO briefing generated successfully',
            'filepath': filepath
        }

        print(json.dumps(result, indent=2))
        sys.exit(0)

    except Exception as e:
        result = {
            'success': False,
            'error': str(e),
            'message': 'Failed to generate CEO briefing'
        }

        print(json.dumps(result, indent=2))
        sys.exit(1)


if __name__ == '__main__':
    main()
