"""Generate native installed/portable releases in explicit GitHub mode, without signing keys."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--payload',type=Path,required=True)
    parser.add_argument('--engine-dir',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--previous',type=Path)
    parser.add_argument('--reuse-payload',action='store_true',help='Package an already prepared payload without refreshing repository outputs or rebuilding the application.')
    args=parser.parse_args()
    repo=Path(__file__).resolve().parents[2]
    payload=args.payload.resolve(strict=True);engines=args.engine_dir.resolve(strict=True);output=args.out.resolve()
    if output==payload or output.is_relative_to(payload) or output.exists() and any(output.iterdir()):parser.error('Use a fresh release directory outside the payload.')
    if (payload/'_cyinstall').exists():parser.error('Supply the raw build; CyInstaller creates portable registrations.')
    manifest=repo/'.cyinstaller/cyinstaller.json';value=json.loads(manifest.read_text('utf-8'))
    if value['signing']!={'mode':'github'}:parser.error('This release workflow requires explicit GitHub-only mode.')
    version=json.loads((repo/'studio/package.json').read_text())['version']
    if json.loads((payload/'app/cydoc/studio/package.json').read_text())['version']!=version:parser.error('Payload/source version mismatch.')
    windows=sys.platform=='win32';suffix='.exe' if windows else '';engine=engines/('cyinstall'+suffix)
    if not engine.is_file() or not (engines/('cyinstall-ui'+suffix)).is_file():parser.error('Supply the matching native CLI and UI.')
    if args.previous and json.loads(args.previous.read_text()).get('signing')!={'mode':'github'}:
        parser.error('An Ed25519 release cannot downgrade trust. Use the documented retained-data reinstall migration.')
    environment=dict(os.environ)
    for name in ('CYINSTALLER_SIGNING_KEY','CYINSTALLER_SIGNING_KEY_FILE','CYINSTALLER_ROTATE_FROM_KEY'):environment.pop(name,None)
    if not args.reuse_payload:
        subprocess.run([sys.executable,str(repo/'studio/desktop/prepare_package.py'),str(payload),'--refresh'],env=environment,check=True)
    subprocess.run([str(engine),'manifest','validate',str(manifest)],env=environment,check=True)
    command=[str(engine),'release','--manifest',str(manifest),'--changelog',str(repo/'CHANGELOG.md'),'--app-dir',str(payload),
             '--version',version,'--platform','win-x64' if windows else 'linux-x64','--out',str(output)]
    if args.previous:command+=['--previous',str(args.previous.resolve(strict=True))]
    subprocess.run(command,env=environment,check=True)
    if (output/'update.json.sig').exists():raise RuntimeError('A GitHub-only release must not contain a signature.')
    print('Native GitHub-mode setup, updater and autonomous portable assets generated. Nothing published.',flush=True)


if __name__=='__main__':main()
