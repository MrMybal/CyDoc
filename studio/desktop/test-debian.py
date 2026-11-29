"""Run inside the owned Ubuntu validation container, with a private Xvfb display."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shlex
import signal
import select
import subprocess
import sys
import time
import http.server
import ssl
import threading
import shutil
from urllib.parse import urlparse
sys.path.insert(0,str(Path(__file__).resolve().parent/'app'))
from sdk import StudioClient


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',type=Path,required=True)
    args=parser.parse_args()
    assert sys.platform=='linux' and os.environ.get('CYDOC_DEBIAN_CONTAINER')=='1'
    assert Path('/.dockerenv').exists() or Path('/run/.containerenv').exists()
    work=args.report.parent;work.mkdir(parents=True,exist_ok=True)
    if not os.environ.get('DISPLAY'):
        # Readiness through a pipe also works when this supervisor is PID 1;
        # xvfb-run's parent-signal handshake can stall in that configuration.
        reader,writer=os.pipe()
        with (work/'xvfb.log').open('w') as log:
            display=subprocess.Popen(['Xvfb','-displayfd',str(writer),'-screen','0','1600x1000x24','-nolisten','tcp'],pass_fds=(writer,),stdout=log,stderr=log)
            os.close(writer)
            try:
                assert select.select([reader],[],[],30)[0],'Private Xvfb did not become ready.'
                number=os.read(reader,32).decode().strip();assert number.isdigit()
                result=subprocess.run([sys.executable,__file__,'--report',str(args.report)],env=dict(os.environ,DISPLAY=':'+number))
                raise SystemExit(result.returncode)
            finally:
                os.close(reader)
                if display.poll() is None:display.terminate();display.wait(timeout=15)
    app='mrmybal.cydocstudio';version='0.2.1';future='0.2.2';checks=[];owned=[]
    def run(command,codes=(0,)):
        result=subprocess.run(list(map(str,command)),capture_output=True,text=True,timeout=900)
        with (work/'commands.log').open('a') as log:log.write(json.dumps({'command':str(command[0]),'code':result.returncode,'stdout':result.stdout[-4000:],'stderr':result.stderr[-1500:]})+'\n')
        assert result.returncode in codes,(command,result.returncode,result.stdout[-2500:],result.stderr[-1500:])
        return result
    def checked(name,condition=True):
        assert condition,name
        checks.append(name);print('PASS '+name,flush=True)
    def sha(path):
        with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
    # Native dpkg operations intentionally reject CYI_SANDBOX. Serve a private
    # GitHub-shaped HTTPS feed inside this disposable container instead. Its
    # ephemeral TLS certificate is never an application/update signing key.
    assert not os.environ.get('CYI_SANDBOX')
    tls=Path('/tmp/cydocstudio-validation-tls');tls.mkdir(exist_ok=True)
    run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1','-subj','/CN=github.com',
         '-addext','subjectAltName=DNS:github.com,DNS:api.github.com','-addext','basicConstraints=critical,CA:TRUE',
         '-keyout',tls/'server.key','-out',tls/'server.crt'])
    shutil.copyfile(tls/'server.crt','/usr/local/share/ca-certificates/cydocstudio-validation.crt')
    run(['update-ca-certificates'])
    with Path('/etc/hosts').open('a') as hosts:hosts.write('\n127.0.0.1 github.com api.github.com\n')
    os.environ['NO_PROXY']='github.com,api.github.com,127.0.0.1'
    class Feed(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            path=urlparse(self.path).path
            if path=='/repos/MrMybal/CyDoc/releases':
                body=json.dumps([{'tag_name':'v'+v,'draft':False,'prerelease':False} for v in (future,version)]).encode()
                self.send_response(200);self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body);return
            prefix='/MrMybal/CyDoc/releases/'
            if not path.startswith(prefix):self.send_error(404);return
            parts=path[len(prefix):].split('/')
            if len(parts)==3 and parts[:2]==['latest','download']:tag='v'+future;name=parts[2]
            elif len(parts)==3 and parts[0]=='download':tag,name=parts[1:]
            else:self.send_error(404);return
            file=Path('/feed/MrMybal/CyDoc')/tag/name
            if tag not in ('v'+version,'v'+future) or Path(name).name!=name or not file.is_file():self.send_error(404);return
            self.send_response(200);self.send_header('Content-Length',str(file.stat().st_size));self.end_headers()
            with file.open('rb') as source:shutil.copyfileobj(source,self.wfile)
        def log_message(self,*args):pass
    server=http.server.ThreadingHTTPServer(('127.0.0.1',443),Feed)
    context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);context.load_cert_chain(tls/'server.crt',tls/'server.key')
    server.socket=context.wrap_socket(server.socket,server_side=True)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    profile=Path.home()/'.local/share/CyDocStudio'
    run(['apt-get','install','--reinstall','-y','/release/CyDocStudio-0.2.1-linux-x64.deb'])
    files=run(['dpkg-query','-L','cydocstudio']).stdout.splitlines()
    pointer=next(Path(path) for path in files if path.endswith('/_cyinstall/app-install.json'))
    installed=pointer.parent.parent;engine=installed/'_cyinstall/cyinstall'
    def cy(arguments,codes=(0,)):return run([engine,'--json','--no-elevate',*arguments],codes)
    def package_version():return run(['dpkg-query','-W','-f=${Version}','cydocstudio']).stdout.strip()
    def health(path,process=None):
        deadline=time.monotonic()+90
        while not path.exists():
            assert time.monotonic()<deadline and (process is None or process.poll() is None),str(path)
            time.sleep(.1)
        value=json.loads(path.read_text());assert value['ready'] and value['confirmed'] and not value['portable']
        return value
    def launch(name):
        target=work/(name+'-health.json');target.unlink(missing_ok=True)
        log=(work/(name+'.log')).open('w')
        process=subprocess.Popen([str(installed/'CyDocStudio'),'--health-report',str(target),'--exit-after','600'],stdout=log,stderr=log)
        owned.append(process);return process,health(target,process)
    try:
        checked('APT installs the actual GitHub-mode Debian package',package_version()==version)
        (profile/'config').mkdir(parents=True,exist_ok=True)
        (profile/'config/desktop-settings.json').write_text(json.dumps({'language':'fr','theme':'light','textScale':1.0,'port':0}))
        process,state=launch('installed')
        client=StudioClient(state['origin']);project=client.create_project(name='Debian retained',git=False)
        page=client.page(project['id'],'en','overview')
        client.update_page(project['id'],'en','overview',page['body']+'\nRetained Debian page.\n',page['revisionToken'])
        document=profile/'workspace/projects'/project['id']/'.CyDocBuild/manual/en/overview.md';before=sha(document)
        checked('the dpkg-owned native editor initializes and confirms startup',state['version']==version)
        cy(['check'],(100,102))
        damaged=Path('/feed/MrMybal/CyDoc/v0.2.2/CyDocStudio-0.2.2-linux-x64.deb');size=damaged.stat().st_size
        with damaged.open('ab') as stream:stream.write(b'altered')
        try:cy(['update','--download-only'],(4,))
        finally:
            with damaged.open('r+b') as stream:stream.truncate(size)
        checked('the Debian updater refuses an altered SHA-256')
        target=work/'updated-health.json'
        target.unlink(missing_ok=True)
        cy(['update','--apply','--relaunch','--relaunch-args',shlex.join(['--health-report',str(target),'--exit-after','20'])])
        assert process.wait(timeout=60)==0
        state=health(target)
        checked('CyInstaller updates the verified local file through APT and relaunches',package_version()==future and state['version']==future and state['updatedFrom']==version)
        checked('the saved Debian project survives update',sha(document)==before and 'Retained Debian page.' in StudioClient(state['origin']).page(project['id'],'en','overview')['body'])
        deadline=time.monotonic()+90
        while Path('/proc',str(state['pid'])).exists():
            assert time.monotonic()<deadline
            time.sleep(.2)
        cy(['rollback']);cy(['verify'])
        checked('Debian rollback restores the installed package and keeps data',package_version()==version and sha(document)==before)
        process,state=launch('rollback');assert state['version']==version
        process.send_signal(signal.SIGTERM);assert process.wait(timeout=60)==0
        run(['apt-get','remove','-y','cydocstudio'])
        checked('APT removal keeps user documents',sha(document)==before)
        args.report.write_text(json.dumps({'checks':checks,'realAPT':True,'containerOnlyHTTPSFixture':True,'publisherAptRepositoryAdded':False,'privateXvfb':True,'desktopControlled':False},indent=2)+'\n')
    finally:
        for process in owned:
            if process.poll() is None:process.terminate();process.wait(timeout=30)
        server.shutdown();server.server_close()


if __name__=='__main__':main()
