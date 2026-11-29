"""Exercise the real 0.2.0 Ed25519 -> GitHub retained-data reinstall; never uses a key."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import zipfile
from uuid import uuid4
sys.path.insert(0,str(Path(__file__).resolve().parent/'app'))
from sdk import StudioClient


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--old-release',type=Path,required=True)
    parser.add_argument('--release',type=Path,required=True)
    parser.add_argument('--work',type=Path,required=True)
    parser.add_argument('--worker',action='store_true',help=argparse.SUPPRESS)
    args=parser.parse_args()
    if sys.platform!='linux':parser.error('Linux and private Xvfb are required.')
    work=args.work.resolve();old=args.old_release.resolve(strict=True);release=args.release.resolve(strict=True)
    if work.exists():parser.error('Use a fresh disposable work directory.')
    if not args.worker:
        raise SystemExit(subprocess.run(['xvfb-run','-a',sys.executable,__file__,'--old-release',str(old),'--release',str(release),
            '--work',str(work),'--worker'],env=dict(os.environ,CYDOC_MIGRATION_XVFB=uuid4().hex)).returncode)
    assert os.environ.get('CYDOC_MIGRATION_XVFB') and os.environ.get('DISPLAY')
    work.mkdir(parents=True);home=work/'sandbox/home';data=home/'.local/share';profile=data/'CyDocStudio'
    installed=home/'.local/opt/CyDocStudio-CyInstaller';app='mrmybal.cydocstudio'
    env={k:v for k,v in os.environ.items() if k not in ('LD_LIBRARY_PATH','LD_LIBRARY_PATH_ORIG','PYTHONHOME','PYTHONPATH',
        'CYDOC_CYMCP_HOST','CYDOC_STUDIO_ORIGIN','CYDOC_STUDIO_TOKEN','CYI_CAPTURE_LAUNCH','CYI_TEST_FAIL') and not k.startswith('_PYI_')}
    env.update(CYI_SANDBOX=str(work/'sandbox'),HOME=str(home),XDG_DATA_HOME=str(data),XDG_CONFIG_HOME=str(home/'.config'),
               XDG_CACHE_HOME=str(home/'.cache'),XDG_STATE_HOME=str(home/'.local/state'),LIBGL_ALWAYS_SOFTWARE='1',PATH='/usr/bin:/bin',CYI_RELEASES_DIR=str(work/'feed'))
    feed=work/'feed/MrMybal/CyDoc/v0.2.1';feed.mkdir(parents=True)
    for name in ('cyinstaller.json','update.json'):shutil.copy2(release/name,feed/name)
    checks=[]
    def run(executable,arguments,codes=(0,)):
        result=subprocess.run([str(executable),*map(str,arguments)],env=env,capture_output=True,text=True,timeout=900)
        with (work/'commands.log').open('a') as log:log.write(json.dumps({'executable':executable.name,'args':list(map(str,arguments)),'code':result.returncode,'stdout':result.stdout[-5000:],'stderr':result.stderr[-1500:]})+'\n')
        assert result.returncode in codes,(arguments,result.returncode,result.stdout[-2000:],result.stderr[-1500:])
        return result
    def checked(name,condition=True):
        assert condition,name
        checks.append(name);print('PASS '+name,flush=True)
    def digest(path):
        with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
    def receipt():return json.loads((data/'cyinstaller/apps'/app/'receipt.json').read_text())
    old_setup=old/'CyDocStudio-0.2.0-linux-x64-setup.run'
    setup=work/'old-setup.run';shutil.copy2(old_setup,setup);setup.chmod(0o755)
    run(setup,['--lang','en','--capture-dir',work/'old-setup-captures'])
    checked('actual old Ed25519 setup installs unchanged',receipt()['version']=='0.2.0')
    ready=work/'old-service-ready.json';log=(work/'old-service.log').open('w')
    service=subprocess.Popen([str(installed/'runtime/node'),str(installed/'app/cydoc/studio/server/cli.mjs'),'--local','--data',str(profile/'workspace'),
        '--port','0','--ready',str(ready)],env=env,stdin=subprocess.PIPE,stdout=log,stderr=log,text=True)
    try:
        deadline=time.monotonic()+90
        while not ready.exists():
            assert service.poll() is None and time.monotonic()<deadline
            time.sleep(.1)
        project=StudioClient(json.loads(ready.read_text())['origin']).create_project(name='Legacy retained project',git=False)
    finally:
        if service.poll() is None:service.communicate('cydoc:shutdown\n',timeout=60)
    document=next((profile/'workspace/projects'/project['id']).rglob('en/overview.md'))
    marker=profile/'jobs/Workspaces/old-output.txt';marker.parent.mkdir(parents=True,exist_ok=True);marker.write_text('Legacy output retained')
    retained={str(path):digest(path) for path in (document,marker)}
    pointer=installed/'_cyinstall/app-install.json';state=data/'cyinstaller/apps'/app/'receipt.json'
    trust_before=(digest(pointer),digest(state))
    engine=installed/'_cyinstall/cyinstall'
    # An older engine may request a signature before understanding GitHub mode.
    # The current official engine must also refuse the adopted Ed25519 policy;
    # run it separately without replacing the installed engine or trust files.
    run(engine,['--json','--no-elevate','check','--app',app],(4,5))
    archive=release/'cyinstall-linux-x64.zip'
    record=json.loads((release/'update.json').read_text())['assets']['linux-x64']['engine']
    assert digest(archive)==record['sha256']
    current=work/'current-engine';current.mkdir()
    with zipfile.ZipFile(archive) as package:
        for item in package.infolist():
            assert (current/item.filename).resolve().is_relative_to(current)
            package.extract(item,current)
    latest=current/'cyinstall';latest.chmod(0o755)
    refused=run(latest,['--json','--no-elevate','check','--app',app],(4,))
    assert 'Ed25519' in refused.stdout or 'trust' in refused.stdout.lower(),refused.stdout
    checked('old and current engines refuse an ordinary GitHub trust downgrade',(digest(pointer),digest(state))==trust_before)
    run(engine,['--json','--no-elevate','uninstall','--app',app,'--clean','--keep','config,data','--yes'])
    checked('explicit uninstall keeps project files and job output',all(digest(Path(path))==value for path,value in retained.items()))
    run(release/'CyDocStudio-0.2.1-linux-x64-setup.run',['--lang','fr','--capture-dir',work/'new-setup-captures'])
    installed=Path(receipt()['install_dir'])
    assert installed==home/'.local/opt/CyDoc Studio'
    health=work/'new-health.json';log=(work/'new-native.log').open('w')
    native=subprocess.Popen([str(installed/'CyDocStudio'),'--health-report',str(health),'--exit-after','20'],env=env,stdout=log,stderr=log)
    try:
        deadline=time.monotonic()+90
        while not health.exists():
            assert native.poll() is None and time.monotonic()<deadline
            time.sleep(.1)
        value=json.loads(health.read_text())
        checked('new GitHub installation opens the same actual project and confirms startup',value['version']=='0.2.1' and value['confirmed'] and any(row['id']==project['id'] for row in StudioClient(value['origin']).projects()))
        assert native.wait(timeout=90)==0
    finally:
        if native.poll() is None:native.terminate();native.wait(timeout=30)
    checked('reinstall preserves old documents and job output',all(digest(Path(path))==value for path,value in retained.items()))
    checked('new engine policy is explicitly GitHub',json.loads((installed/'_cyinstall/cyinstaller.json').read_text())['signing']=={'mode':'github'})
    run(installed/'_cyinstall/cyinstall',['--json','--no-elevate','uninstall','--app',app,'--clean','--keep','config,data','--yes'])
    (work/'result.json').write_text(json.dumps({'checks':checks,'keysUsed':False,'receiptModified':False,'privateXvfb':True,'desktopControlled':False},indent=2)+'\n')


if __name__=='__main__':main()
