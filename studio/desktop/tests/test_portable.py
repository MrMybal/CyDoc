"""Studio data must follow the generated portable copy, including after relocation."""
import json
from pathlib import Path
import sys
import shutil
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from portable import portable_data_root, studio_data_directory
from updater import UpdateService, APP_ID
from platform_paths import executable_name


def portable(root):
    engine=root/'_cyinstall';engine.mkdir(parents=True)
    for name in ('cyinstall','cyinstall-ui'):(engine/executable_name(name)).write_bytes(b'fixture')
    (engine/'portable.json').write_text(json.dumps({'portable_format':1,'app_id':APP_ID}))
    (engine/'app-install.json').write_text(json.dumps({'app_id':APP_ID,'portable':True,'install_dir':'.'}))
    (engine/'cyinstaller.json').write_text(json.dumps({'app':{'id':APP_ID},'portable':{
        'config':'UserData/config','data':'UserData/jobs','cache':'UserData/browser-profile/Default/Cache','logs':'UserData/logs'}}))
    return root


def test_portable_copies_have_independent_local_data_and_survive_move(tmp_path,monkeypatch):
    first=portable(tmp_path/'first');second=portable(tmp_path/'second')
    for root,text in ((first,'first private document'),(second,'second private document')):
        document=studio_data_directory(root)/'workspace/document.md';document.parent.mkdir(parents=True);document.write_text(text)
        service=UpdateService(root)
        try:assert service.mode=='managed' and service.is_portable
        finally:service.close()
    moved=tmp_path/'moved';shutil.move(str(first),moved)
    monkeypatch.chdir(tmp_path)
    assert portable_data_root(moved)==moved/'UserData'
    assert (studio_data_directory(moved)/'workspace/document.md').read_text()=='first private document'
    assert (studio_data_directory(second)/'workspace/document.md').read_text()=='second private document'
    assert studio_data_directory(moved,'UserData')==moved/'UserData'
    with pytest.raises(ValueError):studio_data_directory(moved,tmp_path/'shared-data')


def test_portable_rejects_wrong_identity_layout_and_external_directory_links(tmp_path):
    root=portable(tmp_path/'portable')
    pointer=root/'_cyinstall/app-install.json';original=pointer.read_text()
    pointer.write_text(json.dumps({'app_id':APP_ID,'portable':True,'install_dir':str(root)}))
    with pytest.raises(ValueError):portable_data_root(root)
    pointer.write_text(original)
    outside=tmp_path/'outside';outside.mkdir()
    try:(root/'UserData').symlink_to(outside,target_is_directory=True)
    except OSError:pytest.skip('Directory symlinks require privileges on this Windows test host.')
    with pytest.raises(ValueError):portable_data_root(root)


def test_portable_receipt_without_marker_is_repair_needed(tmp_path):
    root=portable(tmp_path/'portable');(root/'_cyinstall/portable.json').unlink()
    service=UpdateService(root)
    try:assert service.mode=='repair'
    finally:service.close()


def test_completed_private_job_outputs_follow_a_moved_data_folder(tmp_path):
    from host import Jobs
    old=tmp_path/'original/jobs';descriptor={'id':'cy.doc.studio','operations':[]}
    jobs=Jobs(old,descriptor)
    output=old/'Workspaces/cymcp/completed/outputs/Documentation.zip';output.parent.mkdir(parents=True);output.write_bytes(b'preserved export')
    jobs.save({'jobId':'completed','state':'Completed','workspace':str(output.parents[1]),'outputs':{'result':{'file':str(output)}}})
    jobs.close()
    moved=tmp_path/'moved/jobs';moved.parent.mkdir();shutil.move(str(old),moved)
    jobs=Jobs(moved,descriptor)
    try:
        result=jobs.jobs['completed'];assert Path(result['workspace']).is_relative_to(moved)
        assert Path(result['outputs']['result']['file']).read_bytes()==b'preserved export'
    finally:jobs.close()
