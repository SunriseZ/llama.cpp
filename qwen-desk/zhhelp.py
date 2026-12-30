import re
from pathlib import Path
from zhdict import D
TITLES={
'llama':'统一命令入口','ggml-rpc-server':'远程计算服务，仅用于可信网络','cli':'交互式对话','completion':'文本补全','bench':'推理性能测试','batched-bench':'批处理性能测试','server':'本地 API 服务与模型路由','quantize':'模型量化','gguf-split':'拆分与合并 GGUF','tokenize':'分词与 token 计数','mtmd-cli':'多模态推理','perplexity':'困惑度与基准评测','imatrix':'生成重要性矩阵','fit-params':'估算内存与显存需求','tts':'文字转语音','export-lora':'导出合并 LoRA 的模型','cvector-generator':'生成控制向量','results':'生成或检查结果','batched':'批量并行生成','convert-llama2c-to-ggml':'转换 llama2.c 模型','debug':'张量调试','diffusion-cli':'扩散模型文本生成','embedding':'生成嵌入向量','eval-callback':'查看计算图回调','finetune':'模型微调','gen-docs':'生成项目文档','gguf-hash':'计算或校验 GGUF 文件摘要','gguf':'GGUF 文件读写示例','idle':'空闲状态测试','lookahead':'前瞻解码','lookup-create':'生成查找缓存','lookup-merge':'合并查找缓存','lookup-stats':'查找缓存统计','lookup':'查找解码','mtmd-debug':'多模态编码与预处理调试','parallel':'并行请求示例','passkey':'长上下文口令检索测试','q8dot':'量化点积测试','retrieval':'文本分块与检索','simple-chat':'基础对话示例','simple':'基础生成示例','speculative':'推测解码','speculative-simple':'基础推测解码示例','vdot':'向量点积测试','connect':'连接服务','convert_hf_to_gguf':'将 Hugging Face 模型转换为 GGUF','convert_lora_to_gguf':'将 LoRA 适配器转换为 GGUF','convert_llama_ggml_to_gguf':'将旧版 GGML 模型转换为 GGUF','convert_hf_to_gguf_update':'维护预分词器配置'}
for _name in ('llava-cli','minicpmv-cli','qwen2vl-cli','gemma3-cli'):TITLES[_name]='已弃用的多模态入口'
STATIC={
 'q8dot':('量化点积测试程序，用于比较计算结果和性能。没有标准参数帮助，点击“运行”才会开始测试。','Quantized dot-product test. No standard help. Use Run to start the benchmark.'),
 'vdot':('向量点积测试程序，用于比较计算结果和性能。没有标准参数帮助，点击“运行”才会开始测试。','Vector dot-product benchmark. No standard help. Use Run to start the benchmark.'),
 'gen-docs':('供开发者根据参数定义生成文档。实际运行可能写入项目文件，请先检查工作目录。','Developer utility for generating documentation from option definitions. Running it may write files.'),
}
def short(n):return Path(n).stem.removeprefix('llama-')
def title(n):return TITLES.get(short(n),Path(n).name)
def flag(s):
 m=re.search(r'(?:^|[ ,])(--[\w.-]+)',s)
 return m[1][2:] if m else s.split()[0].strip(',')
EXTRA={
 'gpu-layers':'可填具体层数、auto 或 all。','cache-type-k':'具体类型以当前后端支持为准。','cache-type-v':'具体类型以当前后端支持为准。',
 'load-mode':'可选 auto、none、mmap、mlock、mmap+mlock 或 dio。','lazy-mode':'可选 auto、on 或 off。',
 'reasoning-effort':'常见值有 default、minimal、low、medium、high、xhigh、max。','models-memory-margin':'单位 MiB，按设备设置。','tools':'用逗号分隔工具名，all 开启所有工具。','api-key':'可用逗号分隔多个密钥。','reasoning-format':'可选 none、deepseek 等，具体依模型而定。',
 'split-mode':'none 使用单卡，layer 按层拆分，row 按行拆分，tensor 按张量并行。','target-scoring':'auto 自动选择，estimated 使用估算，measured 使用实测。','spec-draft-ngl':'可填具体层数、auto 或 all。','cache-disk':'提示词可能包含隐私信息，请注意文件权限。'}
OVERRIDE={('bench','output'):'写入标准输出的测试结果格式',('gguf-hash','check'):'根据指定的清单文件校验摘要',('ggml-rpc-server','threads'):'CPU 设备使用的线程数',('gguf-split','split'):'将 GGUF 文件拆成多片，默认执行此操作',('mtmd-debug','prompt'):'调试模式，encode 测试编码，preproc 测试预处理',('mtmd-debug','predict'):'测试图像边长或音频样本数',('bench','fit-ctx'):'适配显存时的最小上下文长度',('bench','device'):'测试使用的设备列表，多设备用斜杠分隔'}
SECTIONS={'common params':'通用参数','sampling params':'采样与生成','speculative params':'推测解码','example-specific params':'当前工具专用参数','options':'可用参数','test parameters':'测试参数','optional arguments':'可选参数','example usage':'使用示例','examples':'使用示例','allowed quantization types':'可用量化类型'}
D.update({'code':'复用已有的 40 字符共享码','tracker':'指定 WebTorrent 跟踪器地址，可重复指定并覆盖默认列表','exit-on-stdin-eof':'标准输入结束时退出，适用于由父进程启动的连接','license':'显示程序及第三方的许可文本'})
OVERRIDE.update({('connect','port'):'本机 llama-server 的端口',('connect','host'):'本机 llama-server 的地址'})
NOTES={
 'connect':'通过 WebRTC 远程访问本地服务。共享码可在网页设置的远程访问页面使用，请妥善保管。',
 'llama':'可用子命令\n  serve      启动 HTTP 服务\n  cli        打开交互命令行\n  download   下载模型\n  service    管理后台服务\n  version    显示版本\n  licenses   查看第三方许可\n  help       列出命令\n\n查看全部命令用 help all，查看子命令帮助用 <command> --help。',
 'gguf':'r  读取文件    w  写入文件    n  跳过张量数据检查。',
 'lookup-merge':'依次填写多个输入文件，最后一个路径是合并后的输出文件。',
 'quantize':'依次填写输入 GGUF、可选输出路径、量化类型和可选线程数。\n示例    model-f16.gguf model-Q4_K_M.gguf Q4_K_M\n--include-weights 与 --exclude-weights 互斥，--target-bpw 与 --target-size 互斥。',
 'gguf-split':'示例    --split --split-max-size 4G model.gguf part\n合并时传入第一片路径和输出文件名。建议先用 --dry-run 预览。',
 'bench':'多个值用逗号分隔，或多次指定同一参数。范围支持 first-last、first-last+step、first-last*mult。',
 'server':'示例    -m "model.gguf" --host 127.0.0.1 --port 8181\n仅在可信环境中启用远程访问、文件读写或命令执行。',
 'simple':'-m 指定模型，-n 指定生成长度，-ngl 指定 GPU 层数，末尾可填提示词。',
 'simple-chat':'-m 指定模型，-c 指定上下文长度，-ngl 指定 GPU 层数。',
 'mtmd-cli':'本地使用需指定 -m 和 --mmproj。也可用 -hf 指定仓库。省略媒体和提示词时进入对话模式。',
 'mtmd-debug':'-p encode 测试编码，-p preproc 测试预处理。图像可以用 white、black、gray 或 cb，音频可用 one、zero 或 half。',
 'tts':'语音参数的可用性取决于模型。可用 -n 限制生成长度。',
 'convert_hf_to_gguf':'位置参数 model 指定本地模型目录。使用 --remote 时填写 Hugging Face 仓库标识。',
 'convert_lora_to_gguf':'位置参数为 LoRA 适配器目录。未给出本地基础模型时可能联网读取配置。',
 'convert_hf_to_gguf_update':'仅供项目维护者使用。运行可能联网下载分词器并更新转换代码。hf_token 是可选访问令牌。'}
def translate(n,raw):
 k=short(n)
 if k in STATIC:return STATIC[k][0]
 if 'deprecated' in raw.lower() and len(raw)<250:return title(n)+'\n\n该工具已弃用，请改用 llama-mtmd-cli。'
 if k not in TITLES and not re.search(r'^\s*--?[\w]',raw,re.M):return '此工具未提供标准参数帮助，以下为原始输出。\n\n'+raw
 out=[title(n)+'   /   '+Path(n).name,'参数框只填写参数，不需要重复输入程序名称。']
 if k in NOTES:out+=['',NOTES[k]]
 lines=raw.splitlines();i=0;cnt=0;unknown=0
 while i<len(lines):
  l=lines[i];i+=1;s=l.strip()
  if not s:continue
  sec=s.strip('- :').lower()
  if sec in SECTIONS:
   out+=['','━━  '+SECTIONS[sec]+'  ━━'];continue
  if re.match(r'(?i)^usage:',s):
   line=s.split(':',1)[1].strip()
   while i<len(lines) and lines[i].startswith('       ') and lines[i].strip():
    line+=' '+lines[i].strip();i+=1
   out+=['','用法    '+line];continue
  if re.match(r'^\s*(?:\d+\s+or\s+|COPY\s+:)',l):
   out.append(s.replace(' or ',' 或 ').replace('only copy tensors, no quantizing','只复制张量，不量化').replace('alias for','等同于').replace('non-linear quantization','非线性量化').replace('quantization','量化').replace('group ','分组大小 '));continue
  if re.match(r'^[ ]{0,6}-[a-zA-Z0-9-]',l) and not s.startswith('---'):
   f=flag(s)
   if k=='mtmd-cli' and l.startswith('  '):continue
   if f in ('-n','-p') and k=='mtmd-debug':continue
   parts=re.split(r'(?<![,])\s{2,}(?!\s*-)',s,1)
   signature=re.sub(r' +',' ',parts[0])
   # Short and long aliases share one command signature.
   if l.startswith('-') and len(l)>40 and l[39]==' ' and '  ' in l[:40].rstrip()[-2:] + l[38:40]:
    signature=re.sub(' +',' ',l[:40].strip())
   if k=='gguf-split' and f in ['no-tensor-first-split','split-max-size']:signature=l[:26].strip()
   block=[s]
   while i<len(lines) and lines[i].startswith('       ') and lines[i].strip():
    block.append(lines[i].strip());i+=1
   full=' '.join(block)
   zh=OVERRIDE.get((k,f),D.get(f))
   if not zh:
    unknown+=1;out+=['','  '+signature,'      新参数，保留原文    '+full];continue
   cnt+=1
   env=re.search(r'\(env: ([\w_]+)\)',full)
   default=re.search(r'(?:\bdefault:\s*|\(default\s+)([^)]+)\)',full,re.I)
   extra=[]
   if default:
    value=default[1].strip()
    for a,b in [('same as ','同 '),('disabled','禁用'),('enabled','启用'),('unused','未使用'),('unset','未设置'),('template taken from model\'s metadata','读取模型元数据中的模板'),('no tools','未启用工具'),('value from HF_TOKEN environment variable','读取环境变量 HF_TOKEN'),('detect from template','从模板判断'),('use host environment','使用主机环境')]:value=value.replace(a,b)
    for a,b in [('loaded from model','读取模型配置'),('read from model','读取模型配置'),('model training context size','模型训练上下文长度'),('full interpolation','完全插值'),('use random seed for -1','-1 表示随机种子'),('behavior unchanged','保持原行为'),('no minimum','不限制最小值'),('no limit','无限制'),('0 for decision models','决策模型为 0'),('0 - disable','0 表示关闭'),('requires cache-ram','需要 cache-ram'),('if number of slots is auto','当槽位数为自动时'),('requires unified KV','需要统一 KV 缓存'),('search in PATH','从 PATH 查找'),('only public addresses','仅限公网地址'),('generate a new one for each run','每次运行时生成'),('no timeout','不限时'),('disabled by default','默认关闭'),('all layers','全部层'),('all available','全部可用'),('number of logical cores','逻辑处理器数量')]:value=value.replace(a,b)
    if len(value)<125:extra.append('默认值 '+value)
   if env:extra.append('环境变量 '+env[1])
   if 'allowed values:' in full:extra.append('可选值 '+full.split('allowed values:')[1].split('(')[0].strip())
   if f.endswith(('-default','-spec')) and 'download' in full:zh+='，可能联网下载权重'
   out+=['','  '+signature,'      '+zh+'。'+EXTRA.get(f,'')]
   if extra:out.append('      '+'    ·    '.join(extra))
   continue
  if re.search(r'(llama[-\w]*\.exe |^llama-\S+ -)',s) and not s.startswith('Run '):out.append('  '+s)
 if not cnt and k not in NOTES and not unknown:return '未获得标准帮助，以下为原始输出。\n'+raw
 return '\n'.join(out)
