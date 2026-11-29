"""Test real default/custom installs and supported relocation using existing binaries."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import time
import zipfile
from uuid import uuid4
sys.path.insert(0,str(Path(__file__).resolve().parent/'app'))
from sdk import StudioClient


def digest(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release',type=Path,required=True)
    parser.add_argument('--previous-release',type=Path,required=True)
    parser.add_argument('--work',type=Path,required=True)
    parser.add_argument('--worker',action='store_true',help=argparse.SUPPRESS)
    args=parser.parse_args()
    windows=sys.platform=='win32';assert windows or sys.platform=='linux'
    release=args.release.resolve(strict=True);previous=args.previous_release.resolve(strict=True);work=args.work.resolve()
    if work.exists():parser.error('Use a fresh disposable directory.')
    script=Path(__file__).resolve();repo=script.parents[2]
    forwarded=['--release',str(release),'--previous-release',str(previous),'--work',str(work)]
    if not args.worker:
        if windows:
            assert work.is_relative_to(repo/'.tmp')
            raise SystemExit(subprocess.run([sys.executable,str(script.with_name('test-native-windows.py')),*forwarded,'--directories-only'],creationflags=subprocess.CREATE_NO_WINDOW).returncode)
        raise SystemExit(subprocess.run(['xvfb-run','-a','-s','-screen 0 1600x1000x24 -nolisten tcp',sys.executable,str(script),*forwarded,'--worker'],env=dict(os.environ,CYDOC_DIRECTORIES_XVFB=uuid4().hex)).returncode)
    if windows:assert os.environ.get('CYDOC_PRIVATE_DESKTOP_VALIDATED')=='1'
    else:assert os.environ.get('CYDOC_DIRECTORIES_XVFB') and os.environ.get('DISPLAY')
    work.mkdir(parents=True);platform='win-x64' if windows else 'linux-x64';suffix='.exe' if windows else ''
    version='0.2.1';future='0.2.2';app='mrmybal.cydocstudio';checks=[];owned=[]
    manifest=json.loads((release/'cyinstaller.json').read_text(encoding='utf-8'))
    assert manifest['app']['name']=='CyDoc Studio' and manifest['app']['id']==app and manifest['install']['allow_custom_dir'] is True
    assert 'default_dir' not in manifest['install'] and manifest['signing']=={'mode':'github'}
    feed=work/'feed/MrMybal/CyDoc';target=feed/('v'+future);target.mkdir(parents=True)
    def link(source,destination):
        try:os.link(source,destination)
        except OSError:shutil.copy2(source,destination)
    for name in ('cyinstaller.json',f'cyinstall-{platform}.zip'):link(release/name,target/name)
    archive=target/f'CyDocStudio-{future}-{platform}.zip';patch=work/'version-patch';names=['app/cydoc/studio/package.json','runtime/desktop/_internal/CyMCP.json']
    with zipfile.ZipFile(release/f'CyDocStudio-{version}-{platform}.zip') as source:
        for name in names:
            value=json.loads(source.read(name));value['version']=future;path=patch/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value))
        if windows:
            with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as output:
                for item in source.infolist():
                    if item.is_dir():continue
                    metadata=copy.copy(item);metadata.compress_type=zipfile.ZIP_STORED
                    with output.open(metadata,'w') as destination:
                        if item.filename in names:destination.write((patch/item.filename).read_bytes())
                        else:
                            with source.open(item) as original:shutil.copyfileobj(original,destination)
        else:
            shutil.copyfile(release/f'CyDocStudio-{version}-{platform}.zip',archive)
            subprocess.run(['zip','-q',str(archive),*names],cwd=patch,check=True)
    tool=work/'engine';tool.mkdir()
    with zipfile.ZipFile(release/f'cyinstall-{platform}.zip') as source:
        assert digest(release/f'cyinstall-{platform}.zip')==json.loads((release/'update.json').read_text(encoding='utf-8'))['assets'][platform]['engine']['sha256']
        for item in source.infolist():
            assert (tool/item.filename).resolve().is_relative_to(tool)
            source.extract(item,tool)
            if not windows and not item.is_dir():(tool/item.filename).chmod((item.external_attr>>16)&0o777 or 0o644)
    engine=tool/('cyinstall'+suffix);engine.chmod(0o755)
    changelog=work/'CHANGELOG.md';changelog.write_text(f'# Local acceptance fixture, never publish\n\n## [{future}]\n- Reused binaries for directory/update acceptance.\n')
    subprocess.run([str(engine),'release-manifest','--manifest',str(repo/'.cyinstaller/cyinstaller.json'),'--changelog',str(changelog),'--version',future,'--assets',str(target)],check=True,stdout=subprocess.DEVNULL)
    def checked(name):
        checks.append(name);(work/'checks.json').write_text(json.dumps(checks,indent=2));print('PASS '+name,flush=True)
    command_count=0
    def run(executable,arguments,env,codes=(0,)):
        nonlocal command_count
        command_count+=1;output=work/f'command-{command_count:02d}.log'
        # A detached relaunch inherits handles. A file lets the engine finish
        # without waiting for all descendants to close captured stdout pipes.
        with output.open('w',encoding='utf-8') as log:
            response=subprocess.run([str(executable),*map(str,arguments)],env=env,stdout=log,stderr=log,timeout=900,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        result=subprocess.CompletedProcess(response.args,response.returncode,output.read_text('utf-8',errors='replace'),'')
        with (work/'commands.log').open('a') as log:log.write(json.dumps({'executable':executable.name,'args':list(map(str,arguments)),'code':result.returncode,'stdout':result.stdout[-3500:],'stderr':result.stderr[-1500:]})+'\n')
        assert result.returncode in codes,(arguments,result.returncode,result.stdout[-2500:],result.stderr[-1500:])
        return result
    def wait_health(path,process=None):
        end=time.monotonic()+180
        while not path.exists():
            assert time.monotonic()<end and (process is None or process.poll() is None),str(path)
            time.sleep(.1)
        value=json.loads(path.read_text(encoding='utf-8'));assert value['ready'] and value['confirmed'] and not value['portable'];return value
    def wait_pid(pid):
        if windows:
            import ctypes
            from ctypes import wintypes
            kernel=ctypes.WinDLL('kernel32',use_last_error=True)
            kernel.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];kernel.OpenProcess.restype=wintypes.HANDLE
            kernel.WaitForSingleObject.argtypes=[wintypes.HANDLE,wintypes.DWORD];kernel.CloseHandle.argtypes=[wintypes.HANDLE]
            handle=kernel.OpenProcess(0x00100000,False,pid)
            if handle:
                try:assert kernel.WaitForSingleObject(handle,90000)==0
                finally:kernel.CloseHandle(handle)
        else:
            end=time.monotonic()+90
            while Path('/proc',str(pid)).exists():assert time.monotonic()<end;time.sleep(.2)
    try:
        for case in ('default','custom','legacy'):
            sandbox=work/case/'sandbox';home=sandbox/'home';data=sandbox/'LocalAppData' if windows else home/'.local/share';profile=data/'CyDocStudio'
            env={k:v for k,v in os.environ.items() if k not in ('LD_LIBRARY_PATH','LD_LIBRARY_PATH_ORIG','PYTHONHOME','PYTHONPATH','CYDOC_CYMCP_HOST','CYDOC_STUDIO_ORIGIN','CYDOC_STUDIO_TOKEN','CYI_CAPTURE_LAUNCH','CYI_TEST_FAIL') and not k.startswith('_PYI_')}
            env.update(CYI_SANDBOX=str(sandbox),HOME=str(home),XDG_DATA_HOME=str(data),XDG_CONFIG_HOME=str(home/'.config'),XDG_CACHE_HOME=str(home/'.cache'),XDG_STATE_HOME=str(home/'.local/state'),CYI_RELEASES_DIR=str(work/'feed'),CODEX_HOME=str(home/'.codex'),LIBGL_ALWAYS_SOFTWARE='1')
            temporary=work/case/'tmp';temporary.mkdir(parents=True,exist_ok=True)
            env['TMPDIR']=str(temporary)
            if windows:
                system=os.environ['SystemRoot'];env.update(LOCALAPPDATA=str(data),APPDATA=str(sandbox/'AppData'),PATH=os.pathsep.join([system,str(Path(system)/'System32'),str(Path(system)/'System32/Wbem')]))
            programs=data/'Programs' if windows else home/'.local/opt'
            expected=(programs/'CyDoc Studio') if case=='default' else (work/case/'Mon dossier Studio é') if case=='custom' else (programs/'CyDocStudio-CyInstaller')
            setup=(previous if case=='legacy' else release)/f'CyDocStudio-{version}-{platform}-setup{suffix if windows else ".run"}'
            run(setup,['--silent','--lang','fr',*(['--dir',str(expected)] if case=='custom' else [])],env)
            receipt=data/('CyInstaller/apps' if windows else 'cyinstaller/apps')/app/'receipt.json'
            actual=Path(json.loads(receipt.read_text(encoding='utf-8'))['install_dir']).resolve();assert actual==expected.resolve(),(actual,expected)
            assert json.loads((actual/'_cyinstall/cyinstaller.json').read_text(encoding='utf-8'))['app']['name']=='CyDoc Studio'
            checked(case+': actual setup uses the expected destination and product name')
            (profile/'config').mkdir(parents=True,exist_ok=True);(profile/'config/desktop-settings.json').write_text(json.dumps({'language':'fr','theme':'light','port':0,'textScale':1.0}))
            def launch(name,seconds):
                report=work/(case+'-'+name+'-health.json');report.unlink(missing_ok=True)
                executable=actual/'runtime/desktop/CyDocStudioRuntime.exe' if windows else actual/'CyDocStudio'
                with (work/(case+'-'+name+'.log')).open('w') as log:
                    process=subprocess.Popen([str(executable),'--data',str(profile),'--tab','assistant','--health-report',str(report),'--exit-after',str(seconds)],env=env,cwd=actual,stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                owned.append(process);return process,wait_health(report,process)
            process,state=launch('initial',600)
            client=StudioClient(state['origin']);project=client.create_project(name='Retained '+case,git=False);page=client.page(project['id'],'en','overview')
            client.update_page(project['id'],'en','overview',page['body']+'\nRetained directory acceptance.\n',page['revisionToken'])
            settings_before=json.loads((profile/'config/desktop-settings.json').read_text(encoding='utf-8'))
            checked(case+': native startup confirms and the real project saves')
            after=work/(case+'-updated-health.json');after.unlink(missing_ok=True)
            local_engine=actual/('_cyinstall/cyinstall'+suffix)
            run(local_engine,['--json','--no-elevate','update','--apply','--wait-pid',str(state['pid']),'--relaunch','--relaunch-args',(subprocess.list2cmdline if windows else shlex.join)(['--data',str(profile),'--tab','assistant','--health-report',str(after),'--exit-after','20'])],env)
            assert process.wait(timeout=60)==0
            updated=wait_health(after);assert updated['version']==future and updated['updatedFrom']==version
            assert Path(json.loads(receipt.read_text(encoding='utf-8'))['install_dir']).resolve()==actual
            settings_after=json.loads((profile/'config/desktop-settings.json').read_text(encoding='utf-8'))
            assert all(settings_after[key]==settings_before[key] for key in ('language','theme','textScale','port'))
            assert 'Retained directory acceptance.' in StudioClient(updated['origin']).page(project['id'],'en','overview')['body']
            checked(case+': update closes, relaunches and keeps its actual root, settings and project')
            wait_pid(updated['pid'])
            run(local_engine,['--json','--no-elevate','uninstall','--app',app,'--clean','--keep','config,data','--yes'],env)
            assert not (actual/('CyDocStudio'+suffix)).exists() and (profile/'workspace/projects'/project['id']).exists()
            checked(case+': supported uninstall keeps user data')
            if case=='legacy':
                run(release/f'CyDocStudio-{version}-{platform}-setup{suffix if windows else ".run"}',['--silent','--lang','fr'],env)
                actual=Path(json.loads(receipt.read_text(encoding='utf-8'))['install_dir']);assert actual.resolve()==(programs/'CyDoc Studio').resolve()
                process,state=launch('reinstalled',12)
                assert 'Retained directory acceptance.' in StudioClient(state['origin']).page(project['id'],'en','overview')['body'];assert process.wait(timeout=90)==0
                checked('legacy: controlled retained-data reinstall adopts the corrected default without editing a receipt')
                run(actual/('_cyinstall/cyinstall'+suffix),['--json','--no-elevate','uninstall','--app',app,'--clean','--keep','config,data','--yes'],env)
        (work/'result.json').write_text(json.dumps({'platform':platform,'version':version,'fixtureVersionNeverPublished':future,'checks':checks,'privateDesktop':windows,'privateXvfb':not windows,'desktopControlled':False,'receiptsManuallyModified':False},indent=2)+'\n')
    finally:
        for process in owned:
            if process.poll() is None:process.terminate();process.wait(timeout=60)


if __name__=='__main__':main()
