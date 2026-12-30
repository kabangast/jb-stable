import io,os,re,shutil,sys
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); up=os.path.join(root,'upstream')
# '--log http://host:port/' makes a test build that reports its steps there; the normal build sends nothing anywhere.
LOG='--log' in sys.argv; PC=sys.argv[sys.argv.index('--log')+1] if LOG else ''; VER='2.3'; PORT=18190; TID='ELNS00001'; NAME='JB Stable'
D=os.path.join(root,'dist'); shutil.rmtree(D,ignore_errors=True); A=f'{D}/app/{VER}'; os.makedirs(A)
FW=['14.00','14.10','14.20','14.22','14.23','14.40','14.42']
keep=['elfldr.elf','src/core.js','src/main.js','src/userland.js','src/firmware/supported.js','src/firmware/impl.js','src/webkit/arw.js','src/webkit/fontranges-entry.js','src/native/boot.fast.js','src/native/rop.js','src/native/call.js','src/native/arena.js']
keep+=[f'src/firmware/{k}/{f}.js' for k in('offsets','calibration') for f in FW]
for f in keep:
    os.makedirs(os.path.dirname(f'{A}/{f}'),exist_ok=True); shutil.copyfile(f'{up}/{f}',f'{A}/{f}')
def sub(p,pairs):
    s=open(p,encoding='utf-8',newline='').read().replace('\r\n','\n')
    for a,b in pairs:
        n=len(re.findall(a,s,re.S)); assert n==1,(p,a,n); s=re.sub(a,lambda m:b,s,count=1,flags=re.S)
    open(p,'w',encoding='utf-8',newline='\n').write(s)
sub(f'{A}/src/main.js',[
 (r"script\.src = src\.includes\('\?'\) \? src : `\$\{src\}\?v=\$\{CACHE_TAG\}`;","script.src = src;"),
 (r"const CACHE_TAG = String\(Date\.now\(\)\);\n",""),
 (r"const bootScript = .*?await load_script\(bootScript\);","await load_script('src/native/boot.fast.js');"),
 (r"    // NOTE: must be an UNCOMPRESSED host.*?const pmUrl = '[^']*';","    const pmUrl = 'file:/data/elnino_autoloader/autoload.elf';"),
 (r"  const result = await fontranges_main\(\);\n","  const result = await fontranges_main();\n  runlog.finish(result.ok, result.verdict);\n  if (!result.ok && runlog.retry(result.verdict)) return;\n"),
 (r"(?<=supported\.`\);\n)\n  await load_script\(`src/firmware/offsets","\n  if (await runlog.already_on()) return;\n  await runlog.run_bar();\n\n  await load_script(`src/firmware/offsets"),
 (r"is not supported by ElNino\.","is not supported by this app."),
 (r"    logger\.info\(''\);\n    logger\.info\('=== Jailbreak complete[^\n]*\n",""),
 (r"PS5 firmware \$\{fw\} — \$\{supported \? 'supported' : 'not supported'\}","PS5 ${fw}"),
 (r"    const t = document\.getElementById\('status-text'\);\n    if \(t\) t\.textContent = text;\n","    ui_state('fail', 'Jailbreak failed', text, 'This firmware is not supported.');\n"),
 (r"\n// Shown once when the chain succeeds.*?(?=//#endregion)",""),
 (r"  show_success\(\);\n",""),
 (r"    logger\.info\(`via elfldr: \$\{dest\}`\);\n",""),
 (r"Detected PS5 firmware \$\{FW_VERSION\} — supported\.","Firmware ${FW_VERSION} supported"),
 (r"    setTimeout\(\(\) => \{ try \{ window\.location\.href = dest; \} catch \(e\) \{\} \}, 3000\);","    // The PS5's own message first. If it cannot be shown, nothing else changes.\n    setTimeout(() => { fetch('http://127.0.0.1:9021/?uri=' + encodeURIComponent('file:/data/jbstable/notify.elf'), { mode: 'no-cors', cache: 'no-store' }).catch(() => {}); }, 2000);\n    setTimeout(() => { try { window.location.href = dest; } catch (e) {} }, 8000);"),
])
sub(f'{A}/src/core.js',[
 (r"//#region Logger\n",open(f'{root}/page/runlog.js',encoding='utf-8').read()+"//#region Logger\n"+('''// Test builds only: mirrors milestones to the address given at build time.
const PCLOG_URL = '%sl';
const PCLOG_RUN = Date.now().toString(36);
const PCLOG_PROBE = /^(p12v|p12fd-(cpupin|free-reclaim|grow2|scan-progress|retry))/;
let pclog_seq = 0;
function pclog(text) {
  try {
    navigator.sendBeacon(`${PCLOG_URL}?r=${PCLOG_RUN}&n=${++pclog_seq}&t=${Date.now()}`, String(text).slice(0, 4000));
  } catch (ignore_pclog) {}
}
pclog(`START %s ${navigator.userAgent}`);
''' % (PC,VER) if LOG else 'function pclog() {}\n')),
 (r"  log\(prefix, msg\) \{\n","  log(prefix, msg) {\n    pclog(`${prefix} ${msg}`);\n    if (prefix === '[-]') this.restart_notice();\n"),
 (r"    this\.console = document\.getElementById\('console'\);\n","    this.console = document.getElementById('console');\n    runlog.start('%s');\n" % VER),
 (r"    logger\.info\(`Agent: \$\{ua\}`\);\n",""),
 (r"const line = `\$\{prefix\} \$\{String\(msg\)\.replace\(/\\n/g, `\\n\$\{prefix\} `\)\}\\n`;","const line = `${msg}\\n`;"),
 (r"      const el = document\.getElementById\('restart-banner'\);\n      if \(el\) el\.hidden = false;\n","      if (document.documentElement.dataset.state !== 'fail') ui_state('fail', 'Jailbreak failed', '', UI_OFF);\n"),
 (r"  beacon\('VERDICT', value\);","  pclog(`VERDICT ok=${ok ? 1 : 0} ${value}`);\n  beacon('VERDICT', value);"),
])
sub(f'{A}/src/webkit/arw.js',[
 (r"  if \(typeof screen_step === 'function'\) screen_step\(tag, data\);\n","  if (typeof screen_step === 'function') screen_step(tag, data);\n  runlog.note(tag, data);\n"+("  if ((tag === 'PROBE-POST' && PCLOG_PROBE.test(data)) || tag === 'LK-TARGETED') pclog(`. ${data}`);\n" if LOG else "")),
])
for f in ('LICENSE.txt','NOTICE.txt'): shutil.copyfile(f'{root}/page/{f}',f'{A}/{f}')
shutil.copyfile(f'{root}/page/app.css',f'{A}/styles.css')
for d,_,fs in os.walk(A):
    for f in fs:
        if f.endswith(('.js','.html')):
            s=open(f'{d}/{f}',encoding='utf-8').read(); assert '?v=' not in s and 'breadjs.github.io' not in s and 'githubusercontent' not in s,f
rep=lambda s:s.replace('@VER@',VER).replace('@NAME@',NAME).replace('@TID@',TID).replace('@PORT@',str(PORT)).replace('@TELL@',"try { navigator.sendBeacon('%sl?r=installer&n=' + Date.now(), t); } catch (e) {}" % PC if LOG else '')
for a,b in(('installer.html',f'{D}/index.html'),('pointer.html',f'{D}/app/index.html'),('app.html',f'{A}/index.html')):
    open(b,'w',encoding='utf-8',newline='\n').write(rep(open(f'{root}/page/{a}',encoding='utf-8').read()))
open(f'{A}/__complete__','w').write(VER)
main=open(f'{A}/src/main.js',encoding='utf-8').read()
for x in re.findall(r"load_script\(['`]([^'`]+)['`]\)",main):
    for v in FW: assert os.path.isfile(f'{A}/'+x.replace('${FW_VERSION}',v)),x
os.makedirs(f'{root}/gen',exist_ok=True)
open(f'{root}/gen/param.json','w',newline='\n').write(rep('''{
    "titleId": "@TID@",
    "applicationCategoryType": 65536,
    "deeplinkUri": "http://127.0.0.1:@PORT@/app/index.html",
    "localizedParameters": {
        "defaultLanguage": "en-US",
        "en-US": {
            "titleName": "@NAME@ @VER@"
        }
    }
}
'''))
shutil.copyfile(f'{root}/page/icon0.png',f'{root}/gen/icon0.png')
files=[]
for dd,_,fs in os.walk(D):
    for f in fs: files.append('/'+os.path.relpath(f'{dd}/{f}',D).replace(os.sep,'/'))
last=['/app/index.html',f'/app/{VER}/__complete__']; order=sorted(x for x in files if x not in last)+last
if not LOG:
    for f in files:
        assert b'192.168.' not in open(D+f,'rb').read(),f
man='\n'.join(['CACHE MANIFEST',f'# {NAME} {VER}','','CACHE:']+order+['','NETWORK:','/install',*([PC] if LOG else []),'*','','FALLBACK:','/ /index.html',''])
open(f'{D}/cache.appcache','w',newline='\n').write(man); files.append('/cache.appcache')
CT={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'application/javascript','.png':'image/png','.appcache':'text/cache-manifest'}
o=['/* generated */','#include <stddef.h>','typedef struct{const char*path,*type;const unsigned char*data,*end;}Ent;']; t=[]
for i,f in enumerate(sorted(files)):
    o.append(f'__asm__(".section .rodata\\n.global f{i}\\nf{i}:\\n.incbin \\"{D.replace(os.sep,"/")}{f}\\"\\n.global f{i}_e\\nf{i}_e:\\n.byte 0\\n.previous\\n");extern const unsigned char f{i}[],f{i}_e[];')
    t.append(f'{{"{f}","{CT.get(os.path.splitext(f)[1],"application/octet-stream")}",f{i},f{i}_e}}')
for n,f in(('param_json','param.json'),('icon0_png','icon0.png')):
    o.append(f'__asm__(".section .rodata\\n.global {n}\\n{n}:\\n.incbin \\"{root.replace(os.sep,"/")}/gen/{f}\\"\\n.global {n}_e\\n{n}_e:\\n.byte 0\\n.previous\\n");extern const unsigned char {n}[],{n}_e[];')
o.append('static const Ent ents[]={'+',\n'.join(t)+'};'); o.append(f'#define NENTS {len(t)}\n#define PORT {PORT}\n#define TID "{TID}"\n#define APPNAME "{NAME}"\n#define APPVER "{VER}"')
open(f'{root}/gen/files_ver.h','w',newline='\n').write(f'#define APPNAME "{NAME}"\n#define APPVER "{VER}"\n')
if os.path.exists(f'{root}/notify.elf'):
    o.append(f'__asm__(".section .rodata\\n.global note_elf\\nnote_elf:\\n.incbin \\"{root.replace(os.sep,"/")}/notify.elf\\"\\n.global note_elf_e\\nnote_elf_e:\\n.byte 0\\n.previous\\n");extern const unsigned char note_elf[],note_elf_e[];')
open(f'{root}/gen/files.h','w',newline='\n').write('\n'.join(o)+'\n'); 
for f in files:
    if f.endswith(('.html','.css')) or f.endswith('/main.js') or f.endswith('/core.js'):
        for x in re.findall(r'(?i)[^\n]*elnino[^\n]*',open(D+f,encoding='utf-8').read()): print('ElNino text:',f,x.strip()[:140])
print(len(t),'files',sum(os.path.getsize(D+f) for f in files),'bytes')
