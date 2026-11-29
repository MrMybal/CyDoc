"""Merge verified Windows/Linux assets in explicit GitHub-only mode with CyInstaller."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess


def digest(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def main():
    repo=Path(__file__).resolve().parents[2]
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--windows',type=Path,required=True)
    parser.add_argument('--linux',type=Path,required=True)
    parser.add_argument('--engine',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--previous',type=Path)
    args=parser.parse_args()
    output=args.out.resolve()
    if output.exists() and any(output.iterdir()):parser.error('Use a fresh output directory.')
    manifest=repo/'.cyinstaller/cyinstaller.json'
    expected_manifest=digest(manifest)
    version=json.loads((repo/'studio/package.json').read_text())['version']
    app=json.loads(manifest.read_text())['app']
    if args.previous and json.loads(args.previous.read_text()).get('signing')!={'mode':'github'}:
        parser.error('An Ed25519 predecessor requires retained-data reinstall, not an ordinary trust downgrade.')
    selected=[];native_assets={}
    for source,platform in [(args.windows.resolve(strict=True),'win-x64'),(args.linux.resolve(strict=True),'linux-x64')]:
        if output.is_relative_to(source) or source.is_relative_to(output):parser.error('Keep merged output separate from platform staging directories.')
        metadata=json.loads((source/'update.json').read_text())
        if metadata['version']!=version or metadata['app_id']!=app['id'] or metadata.get('signing')!={'mode':'github'} or digest(source/'cyinstaller.json')!=expected_manifest:
            parser.error('Platform version, identity or manifest differs from the source checkout.')
        if set(metadata['assets'])!={platform}:parser.error('Use a native stage containing only its expected platform.')
        assets=metadata['assets'][platform];native_assets[platform]=assets
        if not {'payload','engine','setup','portable','portable_payload'}<=assets.keys():parser.error('Incomplete installed/portable native stage.')
        if platform=='linux-x64' and 'deb' not in assets:parser.error('Missing Debian package.')
        for kind in assets:
            asset=assets[kind]
            if Path(asset['file']).name!=asset['file']:parser.error('Asset names must be flat release filenames.')
            path=source/asset['file']
            if path.stat().st_size!=asset['size'] or digest(path)!=asset['sha256']:parser.error('Invalid platform asset: '+path.name)
            selected.append(path)
        bootstrap=source/(app['file_name']+'-'+platform+'-websetup'+('.exe' if platform.startswith('win') else '.run'))
        if not bootstrap.is_file():parser.error('Missing online bootstrap: '+bootstrap.name)
        # Bootstrap files are covered by their platform's SHA256SUMS rather than update.json.
        sums={name:value for value,name in (line.split('  ',1) for line in (source/'SHA256SUMS.txt').read_text().splitlines())}
        if digest(bootstrap)!=sums.get(bootstrap.name):parser.error('Invalid bootstrap checksum: '+bootstrap.name)
        selected.append(bootstrap)
        for name,checksum in sums.items():
            if name in ('cyinstaller.json','update.json'):continue
            path=source/name
            if path.name!=name or path.suffix=='.sig' or digest(path)!=checksum:parser.error('Invalid stage asset: '+name)
            if path not in selected:selected.append(path)
    output.mkdir(parents=True,exist_ok=True)
    for path in selected:
        try:os.link(path,output/path.name)
        except OSError:shutil.copy2(path,output/path.name)
    shutil.copyfile(manifest,output/'cyinstaller.json')
    command=[str(args.engine.resolve(strict=True)),'release-manifest','--manifest',str(manifest),'--changelog',str(repo/'CHANGELOG.md'),
             '--version',version,'--assets',str(output)]
    if args.previous:command+=['--previous',str(args.previous.resolve(strict=True))]
    subprocess.run(command,check=True)
    # release-manifest discovers installed ZIP/setup assets. Native `release`
    # additionally produces portable and Debian records; retain all verified
    # native records so a merged feed can actually update those installations.
    metadata_path=output/'update.json'
    merged=json.loads(metadata_path.read_text('utf-8'));merged['assets']=native_assets
    metadata_path.write_text(json.dumps(merged,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    sums=''.join(digest(path)+'  '+path.name+'\n' for path in sorted(output.iterdir()) if path.is_file() and path.name!='SHA256SUMS.txt')
    (output/'SHA256SUMS.txt').write_text(sums,encoding='utf-8')
    print('GitHub-mode Windows/Linux release prepared without keys or signatures. Nothing uploaded or published.',flush=True)


if __name__=='__main__':main()
