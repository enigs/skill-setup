#!/usr/bin/env python3
"""Resolve BMAD's current stable npm release before selecting installation pins."""
import datetime
import json
import re
import urllib.request

URL = 'https://registry.npmjs.org/bmad-method/latest'


def stable_release(package):
    version = package.get('version', '')
    if package.get('name') != 'bmad-method' or not isinstance(version, str) or not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise ValueError('The stable BMAD package metadata is missing or names a prerelease.')
    return version


def main():
    request = urllib.request.Request(URL, headers={'User-Agent': 'enigs-skill-setup'})
    with urllib.request.urlopen(request, timeout=30) as response:
        package = json.load(response)
    version = stable_release(package)
    print(json.dumps({'version': version, 'tag': 'v' + version, 'source': URL,
                      'checked_at': datetime.datetime.now(datetime.timezone.utc).isoformat()}, indent=2))


if __name__ == '__main__':
    main()
