"""Exercise Studio's real update action and Later/accept on a private Xvfb display."""
import argparse
import ctypes as c
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--copy',type=Path,required=True)
    parser.add_argument('--fixture',type=Path,required=True)
    parser.add_argument('--work',type=Path,required=True)
    parser.add_argument('--worker',action='store_true',help=argparse.SUPPRESS)
    args=parser.parse_args()
    if sys.platform!='linux':parser.error('Linux is required.')
    root=args.copy.resolve(strict=True);fixture=args.fixture.resolve(strict=True);work=args.work.resolve()
    assert (root/'_cyinstall/portable.json').is_file() and not work.exists()
    if not args.worker:
        raise SystemExit(subprocess.run(['xvfb-run','-a','-s','-screen 0 1600x1000x24 -nolisten tcp',sys.executable,__file__,
            '--copy',str(root),'--fixture',str(fixture),'--work',str(work),'--worker'],env=dict(os.environ,CYDOC_UPDATE_PRIVATE_XVFB='1')).returncode)
    assert os.environ.get('CYDOC_UPDATE_PRIVATE_XVFB')=='1' and os.environ.get('DISPLAY')
    from PIL import ImageGrab
    work.mkdir(parents=True)
    env=dict(os.environ,CYI_SANDBOX=str(fixture/'sandbox'),CYI_RELEASES_DIR=str(fixture/'feed'),LIBGL_ALWAYS_SOFTWARE='1')
    for key in ('CYI_CAPTURE_LAUNCH','CYI_TEST_FAIL','CYDOC_CYMCP_HOST','CYDOC_STUDIO_ORIGIN','CYDOC_STUDIO_TOKEN'):env.pop(key,None)
    x=c.CDLL('libX11.so.6');xt=c.CDLL('libXtst.so.6');D=c.c_void_p;W=c.c_ulong
    x.XOpenDisplay.argtypes=[c.c_char_p];x.XOpenDisplay.restype=D
    display=x.XOpenDisplay(os.environ['DISPLAY'].encode());assert display
    x.XDefaultRootWindow.argtypes=[D];x.XDefaultRootWindow.restype=W
    x.XQueryTree.argtypes=[D,W,c.POINTER(W),c.POINTER(W),c.POINTER(c.POINTER(W)),c.POINTER(c.c_uint)]
    x.XFetchName.argtypes=[D,W,c.POINTER(c.c_void_p)];x.XFree.argtypes=[c.c_void_p]
    x.XGetGeometry.argtypes=[D,W,c.POINTER(W),c.POINTER(c.c_int),c.POINTER(c.c_int),*[c.POINTER(c.c_uint)]*4]
    x.XTranslateCoordinates.argtypes=[D,W,W,c.c_int,c.c_int,c.POINTER(c.c_int),c.POINTER(c.c_int),c.POINTER(W)]
    x.XSync.argtypes=[D,c.c_int];x.XCloseDisplay.argtypes=[D]
    xt.XTestFakeMotionEvent.argtypes=[D,c.c_int,c.c_int,c.c_int,c.c_ulong]
    xt.XTestFakeButtonEvent.argtypes=[D,c.c_uint,c.c_int,c.c_ulong]
    parent=x.XDefaultRootWindow(display)
    def window():
        r=W();p=W();children=c.POINTER(W)();n=c.c_uint();found=[]
        assert x.XQueryTree(display,parent,c.byref(r),c.byref(p),c.byref(children),c.byref(n))
        try:
            for handle in children[:n.value]:
                name=c.c_void_p()
                if x.XFetchName(display,handle,c.byref(name)) and name.value:
                    try:
                        if c.string_at(name).decode(errors='replace').endswith(' - CyDoc Studio'):found.append(handle)
                    finally:x.XFree(name)
        finally:x.XFree(children)
        assert len(found)<=1
        return found[0] if found else None
    def click(handle,later):
        r=W();px=c.c_int();py=c.c_int();width=c.c_uint();height=c.c_uint();border=c.c_uint();depth=c.c_uint()
        assert x.XGetGeometry(display,handle,c.byref(r),c.byref(px),c.byref(py),c.byref(width),c.byref(height),c.byref(border),c.byref(depth))
        assert width.value>=700 and height.value>=500
        child=W();sx=c.c_int();sy=c.c_int()
        assert x.XTranslateCoordinates(display,handle,parent,width.value-(71 if later else 189),height.value-23,c.byref(sx),c.byref(sy),c.byref(child))
        xt.XTestFakeMotionEvent(display,-1,sx,sy,0);x.XSync(display,False);time.sleep(.2)
        xt.XTestFakeButtonEvent(display,1,True,0);x.XSync(display,False);time.sleep(.15)
        xt.XTestFakeButtonEvent(display,1,False,0);x.XSync(display,False)
    def wait(predicate,seconds=120):
        end=time.monotonic()+seconds
        while not predicate():
            assert time.monotonic()<end,'Private update UI did not reach its expected state.'
            time.sleep(.2)
    executable=root/'CyDocStudio';health=work/'initial-health.json';after=work/'updated-health.json'
    receipt=root/'_cyinstall/state/receipt.json';version=json.loads(receipt.read_text())['version']
    # A preceding rollback legitimately skips that fixture version. Reset the
    # user's preference through the engine, without editing its receipt/state.
    subprocess.run([str(root/'_cyinstall/cyinstall'),'--json','config','set','skipped_versions',''],env=env,check=True,stdout=subprocess.DEVNULL)
    log=(work/'native.log').open('w')
    process=subprocess.Popen([str(executable),'--health-report',str(health),'--exit-after','600'],env=env,stdout=log,stderr=log)
    try:
        wait(lambda:health.exists() or process.poll() is not None);assert health.exists()
        for later in (True,False):
            with (work/'update-action.log').open('a') as action_log:
                action=subprocess.run([str(executable),'--update-action','window','--health-report',str(after),'--exit-after','20'],env=env,stdout=action_log,stderr=action_log,timeout=60)
            assert action.returncode==0,'Read update-action.log.'
            wait(window);time.sleep(4)
            ImageGrab.grab(xdisplay=os.environ['DISPLAY']).save(work/('later.png' if later else 'accept.png'))
            click(window(),later)
            if later:
                wait(lambda:not window());assert process.poll() is None and json.loads(receipt.read_text())['version']==version
                print('PASS Studio update action: Later keeps the editor and its version.',flush=True)
            else:
                wait(lambda:after.exists(),180);state=json.loads(after.read_text())
                assert process.wait(timeout=60)==0 and state['ready'] and state['confirmed'] and state['updatedFrom']==version and state['version']!=version
                ImageGrab.grab(xdisplay=os.environ['DISPLAY']).save(work/'updated.png')
                wait(lambda:not Path('/proc',str(state['pid'])).exists(),90)
                if window():click(window(),True)
                print('PASS Studio update action: accept closes, updates, relaunches and confirms.',flush=True)
        (work/'result.json').write_text(json.dumps({'applicationAction':True,'later':True,'accepted':True,'privateXvfb':True,'desktopControlled':False,'version':state['version']},indent=2)+'\n')
    finally:
        if process.poll() is None:process.terminate();process.wait(timeout=30)
        x.XCloseDisplay(display)


if __name__=='__main__':main()
