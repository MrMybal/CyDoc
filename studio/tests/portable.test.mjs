import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp,readFile,writeFile,rename,rm,realpath} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join,dirname,basename} from 'node:path';
import {startStudio} from '../server/server.mjs';

for (const legacy of [false,true]) test(`relocated workspace opens and saves managed pages while retaining external projects${legacy?' from legacy records':''}`,async()=>{
  const scratch=await mkdtemp(join(tmpdir(),'cydoc-relocation-'));
  const original=join(scratch,'original'),moved=join(scratch,'moved'),external=join(scratch,'external-application');
  let app;
  const request=async(path,method='GET',body)=>{
    const response=await fetch(app.origin+'/api/'+path,{method,headers:{'Content-Type':'application/json'},...(body?{body:JSON.stringify(body)}:{})});
    const result=await response.json();assert(response.ok,JSON.stringify(result));return result;
  };
  try{
    app=await startStudio({directory:original,port:0,localOnly:true,allowRoots:[scratch]});
    const owned=await request('projects','POST',{name:'Managed',git:false});
    const attached=await request('projects','POST',{name:'External',path:external,git:false});
    const path=`projects/${owned.id}/pages/en/overview`;
    let page=await request(path);await request(path,'PUT',{body:page.body+'\nBefore moving.\n',revisionToken:page.revisionToken});
    const outside=join(external,'.CyDocBuild/manual/en/overview.md'),before=await readFile(outside,'utf8');
    await app.close();app=null;
    if(legacy){
      const file=join(original,'studio.json'),data=JSON.parse(await readFile(file,'utf8'));
      delete data.projects[owned.id].managed;delete data.projects[attached.id].managed;
      await writeFile(file,JSON.stringify(data));
    }
    await rename(original,moved);
    app=await startStudio({directory:moved,port:0,localOnly:true,allowRoots:[scratch]});
    page=await request(path);assert.match(page.body,/Before moving/);
    await request(path,'PUT',{body:page.body+'\nAfter moving.\n',revisionToken:page.revisionToken});
    assert.match(await readFile(join(moved,'projects',owned.id,'.CyDocBuild/manual/en/overview.md'),'utf8'),/After moving/);
    assert.equal((await request(`projects/${attached.id}/pages/en/overview`)).body.includes('Before moving'),false);
    assert.equal(await readFile(outside,'utf8'),before);
    const saved=JSON.parse(await readFile(join(moved,'studio.json'),'utf8'));
    assert.equal(saved.projects[owned.id].root,await realpath(join(moved,'projects',owned.id)));
    assert.equal(saved.projects[owned.id].managed,true);assert.equal(saved.projects[attached.id].root,await realpath(external));
  }finally{
    if(app)await app.close();
    const target=await realpath(scratch);assert.equal(dirname(target),await realpath(tmpdir()));assert(basename(target).startsWith('cydoc-relocation-'));
    await rm(target,{recursive:true,force:true});
  }
});
