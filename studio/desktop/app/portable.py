"""Validate CyInstaller's generated portable layout before opening private data."""
import json
from pathlib import Path, PurePosixPath
from platform_paths import executable_name

APP_ID = 'mrmybal.cydocstudio'


def portable_data_root(root):
    if root is None:
        return None
    root = Path(root).resolve()
    engine = root/'_cyinstall'
    marker = engine/'portable.json'
    if not marker.exists():
        return None
    for path in (engine, marker, engine/'state', engine/'app-install.json', engine/'cyinstaller.json',
                 engine/executable_name('cyinstall'), engine/executable_name('cyinstall-ui')):
        if not path.resolve().is_relative_to(root):
            raise ValueError('The portable engine escapes its application folder.')
    value = json.loads(marker.read_text('utf-8-sig'))
    pointer = json.loads((engine/'app-install.json').read_text('utf-8-sig'))
    manifest = json.loads((engine/'cyinstaller.json').read_text('utf-8-sig'))
    if (value.get('portable_format') != 1 or value.get('app_id') != APP_ID or
            pointer.get('app_id') != APP_ID or pointer.get('portable') is not True or
            pointer.get('install_dir') != '.' or manifest.get('app', {}).get('id') != APP_ID):
        raise ValueError('Invalid CyInstaller portable identity or receipt.')
    layout = manifest.get('portable', {})
    expected = {'config':'UserData/config', 'data':'UserData/jobs',
                'cache':'UserData/browser-profile/Default/Cache', 'logs':'UserData/logs'}
    for name, relative in expected.items():
        if layout.get(name) != relative:
            raise ValueError('Unsupported Studio portable data layout: '+name)
        path = root.joinpath(*PurePosixPath(relative).parts)
        if not path.resolve().is_relative_to(root):
            raise ValueError('Portable data escapes its application folder.')
    data = root/'UserData'
    for path in (data, data/'workspace', data/'browser-profile', data/'jobs'):
        if not path.resolve().is_relative_to(data.resolve()) or not path.resolve().is_relative_to(root):
            raise ValueError('Portable data contains an external link.')
    return data


def studio_data_directory(root, requested=None):
    data = portable_data_root(root)
    if data is None:
        from platform_paths import default_data_directory
        return Path(requested or default_data_directory()).resolve()
    if requested is not None:
        requested = Path(requested)
        selected = (Path(root)/requested if not requested.is_absolute() else requested).resolve()
        if selected != data.resolve():
            raise ValueError('Portable Studio stores its private data in its own UserData folder.')
    return data.resolve()
