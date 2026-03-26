#!/usr/bin/env python3
"""
Instagram Post Skill Script
Posts content to Instagram with image
"""

import os
import sys
import json

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
sys.path.insert(0, project_root)

from integrations.instagram.instagram_executor import post_to_instagram, generate_instagram_summary


def main():
    """Main execution"""
    if len(sys.argv) < 3:
        print(json.dumps({
            'success': False,
            'error': 'Missing arguments',
            'usage': 'python post_instagram.py "Caption text" "path/to/image.jpg"'
        }))
        sys.exit(1)

    caption = sys.argv[1]
    image_path = sys.argv[2]

    # Validate image exists
    if not os.path.exists(image_path):
        print(json.dumps({
            'success': False,
            'error': 'Image file not found',
            'message': f'Image not found: {image_path}'
        }))
        sys.exit(1)

    # Post to Instagram
    result = post_to_instagram(caption, image_path)

    # Generate summary
    summary = generate_instagram_summary()
    result['summary'] = summary

    # Output result as JSON
    print(json.dumps(result, indent=2))

    sys.exit(0 if result['success'] else 1)


if __name__ == '__main__':
    main()
