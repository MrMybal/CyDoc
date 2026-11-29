"""Validate real portable copies on private Xvfb or an invisible Windows desktop."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import sys
import time
import zipfile
from uuid import uuid4
sys.path.insert(0, str(Path(__file__).resolve().parent/'app'))
from sdk import StudioClient


def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream, 'sha256').hexdigest()


def link_or_copy(source,target):
    try:os.link(source,target)
    except OSError:shutil.copy2(source,target)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release', type=Path, required=True)
    parser.add_argument('--work', type=Path, required=True)
    parser.add_argument('--worker', action='store_true', help=argparse.SUPPRESS)
    args=parser.parse_args()
    if sys.platform not in ('linux','win32'):parser.error('Windows or Linux is required.')
    windows=sys.platform=='win32';platform='win-x64' if windows else 'linux-x64';suffix='.exe' if windows else ''
    work=args.work.resolve();release=args.release.resolve(strict=True)
    if windows and not work.is_relative_to(Path(__file__).resolve().parents[2]/'.tmp'):parser.error('Use an isolated project .tmp directory.')
    if work.exists():parser.error('Use a fresh disposable work directory.')
    if not args.worker:
        if windows:
            raise SystemExit(subprocess.run([sys.executable,str(Path(__file__).with_name('test-native-windows.py')),'--release',str(release),'--work',str(work),'--portable-only'],creationflags=subprocess.CREATE_NO_WINDOW).returncode)
        environment=dict(os.environ, CYDOC_PORTABLE_XVFB=uuid4().hex)
        raise SystemExit(subprocess.run(['xvfb-run','-a','-s','-screen 0 1600x1000x24 -nolisten tcp',sys.executable,__file__,
            '--release',str(release),'--work',str(work),'--worker'],env=environment).returncode)
    if windows:assert os.environ.get('CYDOC_PRIVATE_DESKTOP') and os.environ.get('CYDOC_PRIVATE_DESKTOP_VALIDATED')=='1'
    else:assert os.environ.get('CYDOC_PORTABLE_XVFB') and os.environ.get('DISPLAY')
    work.mkdir(parents=True);owned=[];checks=[];projects={}
    version=json.loads((release/'update.json').read_text())['version']
    parts=list(map(int, version.split('.')));parts[2]+=1;future='.'.join(map(str,parts))
    changelog=work/'CHANGELOG.md';changelog.write_text(f'# Local fixture, never publish\n\n## [{future}]\n- Portable acceptance.\n\n## [{version}]\n- Production.\n')
    app='mrmybal.cydocstudio';home=work/'sandbox/home';data=home/'.local/share'
    if windows:data=work/'sandbox/LocalAppData'
    env={key:value for key,value in os.environ.items() if key not in ('LD_LIBRARY_PATH','LD_LIBRARY_PATH_ORIG','PYTHONPATH','PYTHONHOME',
         'CYDOC_CYMCP_HOST','CYDOC_STUDIO_ORIGIN','CYDOC_STUDIO_TOKEN','CYI_TEST_FAIL','CYI_CAPTURE_LAUNCH') and not key.startswith('_PYI_')}
    env.update(CYI_SANDBOX=str(work/'sandbox'),HOME=str(home),XDG_DATA_HOME=str(data),XDG_CONFIG_HOME=str(home/'.config'),
               XDG_CACHE_HOME=str(home/'.cache'),XDG_STATE_HOME=str(home/'.local/state'),CYI_RELEASES_DIR=str(work/'feed'),
               LIBGL_ALWAYS_SOFTWARE='1',PATH='/usr/bin:/bin')
    if windows:env.update(PATH=os.environ['PATH'],LOCALAPPDATA=str(data),APPDATA=str(work/'sandbox/AppData'),CODEX_HOME=str(home/'.codex'))
    feed=work/'feed/MrMybal/CyDoc';feed.mkdir(parents=True)
    def checked(name,condition=True):
        assert condition,name
        checks.append(name);print('PASS '+name,flush=True)
        (work/'checks.json').write_text(json.dumps(checks,indent=2))
    def run(engine,arguments,codes=(0,)):
        result=subprocess.run([str(engine),'--json','--no-elevate',*map(str,arguments)],env=env,cwd=engine.parent,
                              capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=900,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        events=[]
        for line in result.stdout.splitlines():
            try:
                value=json.loads(line)
                if value.get('type')=='result':events.append(value)
            except (ValueError,AttributeError):pass
        value=events[-1] if events else {}
        with (work/'engine.log').open('a') as log:log.write(json.dumps({'command':arguments[0],'exit':result.returncode,'result':value,'stderr':result.stderr[-1500:]})+'\n')
        assert result.returncode in codes,(arguments,result.returncode,value,result.stderr[-1500:])
        return value
    def extract(archive,root):
        root.mkdir()
        with zipfile.ZipFile(archive) as source:
            for item in source.infolist():
                path=root/item.filename
                assert path.resolve().is_relative_to(root)
                source.extract(item,root)
                if not item.is_dir():path.chmod((item.external_attr>>16)&0o777 or 0o644)
    def health(path,process=None):
        deadline=time.monotonic()+180
        while not path.exists():
            assert time.monotonic()<deadline and (process is None or process.poll() is None),str(path)
            time.sleep(.1)
        value=json.loads(path.read_text());assert value['ready'] and value['confirmed'] and value['portable']
        return value
    def launch(root,name):
        report=work/(name+'-health.json');report.unlink(missing_ok=True);log=(work/(name+'.log')).open('w')
        executable=root/'runtime/desktop/CyDocStudioRuntime.exe' if windows else root/'CyDocStudio'
        process=subprocess.Popen([str(executable),'--health-report',str(report),'--capture',str(work/(name+'.png')),'--exit-after','600'],
                                 env=env,cwd=work,stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        owned.append(process);state=health(report,process);process.studio_root=root;process.studio_pid=state['pid'];return process,state
    def stop(process):
        if windows:
            import ctypes
            from ctypes import wintypes
            user=ctypes.WinDLL('user32',use_last_error=True)
            handle=int(json.loads((process.studio_root/'UserData/jobs/assistant-window.json').read_text())['parent'])
            user.GetWindowThreadProcessId.argtypes=[wintypes.HWND,ctypes.POINTER(wintypes.DWORD)]
            user.PostMessageW.argtypes=[wintypes.HWND,wintypes.UINT,wintypes.WPARAM,wintypes.LPARAM]
            pid=wintypes.DWORD();assert user.GetWindowThreadProcessId(handle,ctypes.byref(pid)) and pid.value==process.studio_pid
            assert user.PostMessageW(handle,0x0010,0,0)
        else:process.send_signal(signal.SIGTERM)
        assert process.wait(timeout=60)==0
    def receipt(root):return json.loads((root/'_cyinstall/state/receipt.json').read_text())
    try:
        first=work/'copy-a';second=work/'copy-b'
        for root in (first,second):extract(release/f'CyDocStudio-{version}-{platform}-portable.zip',root)
        engine=first/('_cyinstall/cyinstall'+suffix)
        for selected in (version,future):
            target=feed/f'v{selected}';target.mkdir()
            for name in ('cyinstaller.json',f'cyinstall-{platform}.zip'):link_or_copy(release/name,target/name)
            archive=target/f'CyDocStudio-{selected}-{platform}-portable-payload.zip'
            if selected==version:link_or_copy(release/f'CyDocStudio-{version}-{platform}-portable-payload.zip',archive)
            else:
                # Preserve all already-compressed runtime entries; replace only version JSON.
                shutil.copyfile(release/f'CyDocStudio-{version}-{platform}-portable-payload.zip',archive)
                patch=work/'version-patch';patch.mkdir()
                names=['app/cydoc/studio/package.json','runtime/desktop/_internal/CyMCP.json']
                with zipfile.ZipFile(archive) as source:
                    for name in names:
                        value=json.loads(source.read(name));value['version']=future
                        path=patch/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value))
                if windows:
                    rewritten=archive.with_suffix('.rewritten.zip')
                    with zipfile.ZipFile(archive) as source,zipfile.ZipFile(rewritten,'w') as output:
                        for item in source.infolist():
                            content=(patch/item.filename).read_bytes() if item.filename in names else source.read(item)
                            item.compress_type=zipfile.ZIP_STORED;output.writestr(item,content)
                    rewritten.replace(archive)
                else:subprocess.run(['zip','-q',str(archive),*names],cwd=patch,check=True)
            raw=target/f'CyDocStudio-{selected}-{platform}.zip'
            link_or_copy(release/f'CyDocStudio-{version}-{platform}.zip' if selected==version else archive,raw)
            run(engine,['release-manifest','--manifest',target/'cyinstaller.json','--changelog',changelog,'--version',selected,'--assets',target])
            # release-manifest discovers installed packages; native release adds
            # its generated portable records afterwards. Preserve that contract.
            metadata=json.loads((target/'update.json').read_text())
            with zipfile.ZipFile(archive) as package:installed_size=sum(item.file_size for item in package.infolist())
            metadata['assets'][platform]['portable_payload']={'file':archive.name,'sha256':sha(archive),'size':archive.stat().st_size,'installed_size':installed_size}
            (target/'update.json').write_text(json.dumps(metadata,indent=2)+'\n')
        for root,label in ((first,'a'),(second,'b')):
            process,state=launch(root,'initial-'+label)
            client=StudioClient(state['origin']);project=client.create_project(name='Portable '+label,git=False);projects[label]=project['id']
            page=client.page(project['id'],'en','overview')
            client.update_page(project['id'],'en','overview',page['body']+'\nPrivate portable text '+label+'\n',page['revisionToken'])
            marker=root/'UserData/jobs/Workspaces/retained.txt';marker.parent.mkdir(parents=True,exist_ok=True);marker.write_text(label)
            checked('copy '+label+' starts with local data and confirms its own receipt',receipt(root)['version']==version)
            stop(process)
        retained_b={str(path.relative_to(second)):sha(path) for path in second.rglob('*') if path.is_file()}
        # A distinct ordinary installation shares the app ID but has separate engine state/data.
        installed=data/'Programs/CyDocStudio-InstalledFixture' if windows else home/'.local/opt/CyDocStudio-InstalledFixture'
        # Use the standalone engine outside the portable folder for the ordinary install.
        ordinary=work/'ordinary-engine';ordinary.mkdir()
        shutil.copy2(engine,ordinary/('cyinstall'+suffix));shutil.copy2(first/('_cyinstall/cyinstall-ui'+suffix),ordinary/('cyinstall-ui'+suffix))
        run(ordinary/('cyinstall'+suffix),['install','--repo','MrMybal/CyDoc','--version',version,'--dir',installed,'--defaults'])
        ordinary_receipt=data/('CyInstaller/apps' if windows else 'cyinstaller/apps')/app/'receipt.json';retained_install=sha(ordinary_receipt)
        moved=work/'moved portable a';assert first.resolve().parent==work and moved.resolve().parent==work
        first.rename(moved);first=moved;engine=first/('_cyinstall/cyinstall'+suffix)
        process,state=launch(first,'moved-a')
        checked('moving copy a keeps its actual saved page', 'Private portable text a' in StudioClient(state['origin']).page(projects['a'],'en','overview')['body'])
        corrupted=feed/f'v{future}'/f'CyDocStudio-{future}-{platform}-portable-payload.zip';size=corrupted.stat().st_size
        with corrupted.open('ab') as stream:stream.write(b'altered')
        try:run(engine,['update','--download-only'],(4,))
        finally:
            with corrupted.open('r+b') as stream:stream.truncate(size)
        checked('portable update refuses an altered SHA-256')
        after=work/'updated-a-health.json'
        run(engine,['update','--apply','--relaunch','--relaunch-args',(subprocess.list2cmdline if windows else shlex.join)(['--health-report',str(after),'--exit-after','20'])])
        assert process.wait(timeout=60)==0
        updated=health(after)
        checked('moved copy a closes, updates, relaunches and confirms',receipt(first)['version']==future and updated['version']==future and updated['updatedFrom']==version)
        deadline=time.monotonic()+90
        def alive(pid):
            if not windows:return Path('/proc',str(pid)).exists()
            import ctypes
            from ctypes import wintypes
            kernel=ctypes.WinDLL('kernel32',use_last_error=True)
            kernel.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];kernel.OpenProcess.restype=wintypes.HANDLE
            kernel.CloseHandle.argtypes=[wintypes.HANDLE];kernel.WaitForSingleObject.argtypes=[wintypes.HANDLE,wintypes.DWORD]
            handle=kernel.OpenProcess(0x00100000,False,pid)
            if not handle:return False
            try:return kernel.WaitForSingleObject(handle,0)==258
            finally:kernel.CloseHandle(handle)
        while alive(updated['pid']):
            assert time.monotonic()<deadline
            time.sleep(.2)
        checked('copy b and the ordinary installation stay unchanged',sha(ordinary_receipt)==retained_install and all(sha(second/name)==value for name,value in retained_b.items()))
        moved=work/'moved again a';assert first.resolve().parent==work and moved.resolve().parent==work
        first.rename(moved);first=moved;engine=first/('_cyinstall/cyinstall'+suffix)
        run(engine,['rollback']);run(engine,['verify'])
        process,state=launch(first,'rolled-back-a')
        checked('rollback works after a second move and keeps user work',receipt(first)['version']==version and (first/'UserData/jobs/Workspaces/retained.txt').read_text()=='a' and 'Private portable text a' in StudioClient(state['origin']).page(projects['a'],'en','overview')['body'])
        stop(process)
        run(ordinary/('cyinstall'+suffix),['uninstall','--app',app,'--clean','--keep','config,data','--yes'])
        (work/'result.json').write_text(json.dumps({'version':version,'fixtureVersion':future,'checks':checks,'privateXvfb':not windows,'privateWindowsDesktop':windows,'desktopControlled':False,'keysGenerated':False},indent=2)+'\n')
    finally:
        for process in owned:
            if process.poll() is None:process.terminate();process.wait(timeout=30)


if __name__=='__main__':main()
