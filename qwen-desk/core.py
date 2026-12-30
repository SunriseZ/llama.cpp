import os,re,hashlib,requests,zipfile,shutil,subprocess,json,time,socket,threading,sys
from pathlib import Path
ROOT=Path(os.environ['LOCALAPPDATA'])/'QwenDesk'
ROOT.mkdir(parents=True,exist_ok=True)
GH='https://github.com/ggml-org/llama.cpp/releases'
HF='https://huggingface.co/Chungulus/Qwen4-35B-A3B-Uncensored-GGUF'
stem='Qwen4-35B-A3B-Uncensored-'
names=[stem+f'Q2_K-{i:05}-of-00003.gguf' for i in range(1,4)]+['ple-'+stem+'Q4_0.gguf']
def get(url,**kw):
 r=requests.get(url,timeout=(10,35),**kw)
 r.raise_for_status()
 return r
def engine():
 tags=re.findall(r'expanded_assets/(b\d+)"',get(GH).text)
 for tag in tags[:5]:
  html=get(GH+'/expanded_assets/'+tag).text
  assets=dict(re.findall(r'href="([^"]+\.zip)"(?:(?!href="[^"]+\.zip").)*?sha256:([a-f0-9]{64})',html,re.S))
  fs=[]
  for pre in ['llama-'+tag,'cudart-llama']:
   n=pre+'-bin-win-cuda-12.4-x64.zip'
   p='/ggml-org/llama.cpp/releases/download/'+tag+'/'+n
   if p in assets:fs.append((n,'https://github.com'+p,assets[p],0))
  if len(fs)==2:return tag,fs
 raise ValueError('CUDA 12.4 x64')
def model():
 d=get(HF.replace('.co/','.co/api/models/')+'?blobs=true').json()
 files={x['rfilename']:x for x in d['siblings']}
 fs=[(n,HF+'/resolve/'+d['sha']+'/'+n,files[n]['lfs']['sha256'],files[n]['size']) for n in names]
 return d['sha'],fs
def apprelease(repo):
 if not re.fullmatch(r'[\w.-]+/[\w.-]+',repo):raise ValueError('owner/repo')
 url='https://github.com/'+repo+'/releases/latest'
 tag=get(url).url.split('/')[-1]
 if not re.fullmatch(r'v?\d+\.\d+\.\d+',tag):raise ValueError('v1.0.0')
 return tag,url
def writejson(path,data):
 tmp=path.with_suffix('.tmp')
 tmp.write_text(json.dumps(data),encoding='utf8')
 tmp.replace(path)
def readjson(path):
 try:return json.loads(path.read_text(encoding='utf8'))
 except Exception:return {}
def verify(p,sha,stop):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(4<<20):
   if stop.is_set():raise InterruptedError()
   h.update(b)
 return h.hexdigest()==sha
def download(info,folder,report,stop):
 n,url,sha,size=info
 p=folder/n
 tmp=folder/(sha+'.part')
 report('verify',n,0)
 if p.exists() and verify(p,sha,stop):return p
 if tmp.exists() and size and tmp.stat().st_size>=size:
  if verify(tmp,sha,stop):tmp.replace(p);return p
  tmp.unlink()
 for i in range(4):
  if stop.is_set():raise InterruptedError()
  pos=tmp.stat().st_size if tmp.exists() else 0
  if shutil.disk_usage(folder).free<max(0,size-pos)+1024**3:raise OSError('Disk space')
  try:
   with requests.get(url,headers={'Range':f'bytes={pos}-','Accept-Encoding':'identity'},stream=True,timeout=(12,50)) as r:
    if r.status_code==416 and tmp.exists():tmp.unlink();continue
    r.raise_for_status()
    if r.status_code==200:pos=0
    elif not r.headers.get('Content-Range','').startswith(f'bytes {pos}-'):raise ValueError('Range')
    total=size or pos+int(r.headers.get('Content-Length',0))
    last=0
    with tmp.open('ab' if pos else 'wb') as f:
     for b in r.iter_content(1024*512):
      if stop.is_set():raise InterruptedError()
      f.write(b);pos+=len(b)
      if time.time()-last>.25:
       report('download',f'{n}   {pos/1e6:.0f} / {total/1e6:.0f} MB',int(100*pos/max(1,total)));last=time.time()
    if size and pos<size:continue
   break
  except requests.RequestException:
   if i==3:raise
   stop.wait(2)
 report('verify',n,99)
 if not verify(tmp,sha,stop):tmp.unlink();raise ValueError('SHA-256 '+n)
 tmp.replace(p)
 return p
def install(kind,release,report,stop):
 tag,files=release
 folder=ROOT/('engine/'+tag if kind=='e' else 'models')
 folder.mkdir(parents=True,exist_ok=True)
 for info in files:
  p=download(info,folder,report,stop)
  if kind=='e':
   with zipfile.ZipFile(p) as z:
    for item in z.infolist():
     n=Path(item.filename).name
     if re.fullmatch(r'[\w.+-]+\.(dll|exe)',n,re.I):
      with z.open(item) as src,(folder/n).open('wb') as dst:shutil.copyfileobj(src,dst)
   p.unlink()
 if kind=='e':
  test=subprocess.run([folder/'llama-server.exe','--help'],cwd=folder,creationflags=0x08000000,capture_output=True,timeout=45)
  if test.returncode or b'--shard' not in test.stdout+test.stderr:raise RuntimeError('llama-server --help '+str(test.returncode))
 return tag

FORK='https://github.com/SunriseZ/llama.cpp'
def forkhead():
 s=get(FORK).text
 m=re.search(r'"currentOid":"([0-9a-f]{40})"',s)
 if not m:raise ValueError('GitHub HEAD')
 return m[1],re.search(r'"defaultBranch":"([^"]+)"',s)[1]
def catalog(repo):
 repo=repo.strip().removeprefix('https://huggingface.co/').strip('/')
 if not re.fullmatch(r'[\w-][\w.-]*/[\w-][\w.-]*',repo):raise ValueError('owner/repo')
 d=get('https://huggingface.co/api/models/'+repo+'?blobs=true').json()
 from urllib.parse import quote
 result=[]
 for x in d['siblings']:
  n=x['rfilename'];sha=(x.get('lfs') or {}).get('sha256','')
  if not n.lower().endswith('.gguf') or not re.fullmatch('[a-f0-9]{64}',sha):continue
  if not all(re.fullmatch(r'[\w+() -][\w+(). -]*',part) and not part.endswith((' ','.')) and not os.path.isreserved(part) for part in n.split('/')):continue
  result.append((n,'https://huggingface.co/'+repo+'/resolve/'+d['sha']+'/'+quote(n),sha,x['size']))
 return repo,d['sha'],result
def acquire(repo,rev,files,report,stop):
 base=ROOT/'library'/repo/rev[:12]
 for i,(n,url,h,size) in enumerate(files):
  folder=base/Path(n).parent;folder.mkdir(parents=True,exist_ok=True)
  download((Path(n).name,url,h,size),folder,lambda op,name,v:report(op,f'{i+1}/{len(files)}  {name}',v),stop)
 return str(base)
def snapshot(sha,report,stop):
 if not re.fullmatch('[0-9a-f]{40}',sha):raise ValueError('HEAD')
 base=ROOT/'sources';base.mkdir(exist_ok=True)
 src=base/('llama.cpp-'+sha)
 if (src/'.complete').exists():return src
 archive=base/(sha+'.zip')
 with get('https://codeload.github.com/SunriseZ/llama.cpp/zip/'+sha,stream=True) as r,archive.open('wb') as f:
  for b in r.iter_content(1<<20):
   if stop.is_set():raise InterruptedError()
   f.write(b);report('download',f'SunriseZ   {f.tell()/1e6:.0f} MB',0)
 with zipfile.ZipFile(archive) as z:
  for item in z.infolist():
   if not (base/item.filename).resolve().is_relative_to(src.resolve()):raise ValueError('Archive path')
  z.extractall(base)
 (src/'.complete').touch();archive.unlink()
 return src
KIT=[
('llvm.zip','https://github.com/mstorsjo/llvm-mingw/releases/download/20261215/llvm-mingw-20261215-ucrt-x86_64.zip','3a8a99a53ba23f48e8f9c41214e3170a97aeb1b0b7d9dd2eb4e2c514669a2797',0),
('cmake.zip','https://files.pythonhosted.org/packages/2c/ce/475f5b71b30c31072d2ad0740fac7a34c9971e94aea4ee9bf64813dba7ad/cmake-4.5.2-py3-none-win_amd64.whl','e09c9d6a270c6c2dbf3cc281003c2e9b99d6675a17256b6ea8bbf27be88c88e4',0),
('ninja.zip','https://files.pythonhosted.org/packages/3f/dd/3766b5f4d32e8a9b97d195496b0b01fbbe2e1a41669dab0cd6492a6ce199/ninja-1.13.2-py3-none-win_amd64.whl','1293f4078278b70d0ee4b6cc8f3a9e030656c9b2f59909970343c4fe76070118',0)]
def publish(src,build,cc,sha):
 folder=ROOT/'engine'/('fork-'+sha[:12]);folder.mkdir(parents=True,exist_ok=True)
 for f in list((build/'bin').glob('*.exe'))+list((build/'bin').glob('*.dll'))+[cc/n for n in ['libc++.dll','libunwind.dll','libwinpthread-1.dll','libomp.dll']]+[src/'LICENSE']:
  shutil.copy2(f,folder/f.name)
 for n in ['llama-server','llama-bench']:
  subprocess.run([folder/(n+'.exe'),'--help'],cwd=folder,capture_output=True,timeout=45,check=True,creationflags=0x08000000)
 (folder/'revision.txt').write_text(sha)
 return folder.name
def buildfork(sha,report,stop):
 src=snapshot(sha,report,stop);chatassets(src)
 kit=ROOT/'kit';kit.mkdir(exist_ok=True)
 for info in KIT:
  marker=kit/(info[2]+'.ready')
  if not marker.exists():
   archive=download(info,kit,report,stop)
   with zipfile.ZipFile(archive) as z:z.extractall(kit)
   marker.touch()
 cc=kit/'llvm-mingw-20261215-ucrt-x86_64/bin'
 cm=kit/'cmake/data/bin'
 ninja=kit/'ninja-1.13.2.data/scripts'
 env=dict(os.environ);env['PATH']=os.pathsep.join(map(str,[cc,cm,ninja,env['PATH']]));env['HF_UI_VERSION']='latest'
 build=ROOT/'build'/sha[:12]
 config=['-G','Ninja','-S',src,'-B',build,'-DCMAKE_BUILD_TYPE=Release','-DCMAKE_C_COMPILER=clang','-DCMAKE_CXX_COMPILER=clang++','-DLLAMA_BUILD_TESTS=OFF','-DLLAMA_BUILD_EXAMPLES=ON','-DGGML_RPC=ON','-DLLAMA_OPENSSL=OFF','-DLLAMA_BUILD_UI=ON','-DLLAMA_BUILD_COMMIT='+sha[:9],'-DGGML_NATIVE=OFF','-DGGML_OPENMP=OFF','-DCMAKE_CXX_FLAGS_RELEASE=-O2 -DNDEBUG -D_WIN32_WINNT=0x0A00']
 with (ROOT/'build.log').open('wb') as log:
  for args in [config,['--build',build,'-j','6']]:
   if stop.is_set():raise InterruptedError()
   report('build',sha[:12],0)
   p=subprocess.Popen([cm/'cmake.exe',*args],env=env,cwd=src,stdout=log,stderr=log,creationflags=0x08000000)
   while p.poll() is None:
    if stop.wait(.75):
     subprocess.run(['taskkill.exe','/PID',str(p.pid),'/T','/F'],creationflags=0x08000000,capture_output=True)
     raise InterruptedError()
    with (ROOT/'build.log').open('rb') as f:
     f.seek(max(0,os.fstat(log.fileno()).st_size-2048))
     m=re.findall(rb'\[(\d+)/(\d+)\]',f.read())
     if m:
      a,b=map(int,m[-1]);report('build',f'{a} / {b}',int(100*a/b))
   if p.returncode:raise RuntimeError(str(ROOT/'build.log'))
 return publish(src,build,cc,sha)
def chatassets(src):
 import base64,tarfile,io
 dist=src/'ui/apps/chat/dist'
 if (dist/'index.html').exists():return
 if not (src/'ui/apps/chat/package.json').exists():return
 version=json.loads((src/'ui/apps/chat/package.json').read_text(encoding='utf8'))['version']
 if version!='0.5.0':return
 data=get('https://registry.npmjs.org/@ggml-org/llama-chat/-/llama-chat-0.5.0.tgz').content
 if base64.b64encode(hashlib.sha512(data).digest()).decode()!='rN69+/6yuq7d4a5bBi036aL+LV1e9oR8QVWjeFc1S70Y+zJM/dzTBU5TNRtpDTCFOJLm1FQNETBzYduNX/USUw==':raise ValueError('Llama Chat SHA512')
 with tarfile.open(fileobj=io.BytesIO(data)) as z:
  for f in z:
   if f.isfile() and f.name.startswith('package/dist/'):
    path=dist/f.name[13:]
    if not path.resolve().is_relative_to(dist.resolve()):raise ValueError('dist')
    path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(z.extractfile(f).read())
