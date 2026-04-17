#!/usr/bin/env python3
"""Inject base64 images from image-manifest.json into HTML template files.
Replaces __IMG:key__ placeholders with actual data URIs."""

import json
import sys
import os

def main():
    manifest_path = os.path.join(os.path.dirname(__file__), 'public/images/image-manifest.json')
    with open(manifest_path) as f:
        images = json.load(f)

    for template_file in sys.argv[1:]:
        with open(template_file) as f:
            html = f.read()

        count = 0
        for key, data_uri in images.items():
            placeholder = f'__IMG:{key}__'
            if placeholder in html:
                html = html.replace(placeholder, data_uri)
                count += 1

        with open(template_file, 'w') as f:
            f.write(html)

        size_kb = len(html) / 1024
        print(f'✅ {os.path.basename(template_file)}: {count} images injected, {size_kb:.0f} KB')

if __name__ == '__main__':
    main()
