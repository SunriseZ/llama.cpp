from core import *
import zhhelp
import zlib,base64
from PySide6.QtCore import Qt,Signal,QTimer,QUrl
from PySide6.QtGui import QIcon,QDesktopServices,QTextCursor
from PySide6.QtWidgets import *
from html import escape
import copy
VERSION='2.1.0'
CFG=ROOT/'prefs.json'
INST=ROOT/'installed.json'
style="""
QWidget{font-family:'Microsoft YaHei UI','Segoe UI';font-size:14px;color:#182c35}
QMainWindow,#page{background:#f6f8fa}
#side{background:#fff;border-right:1px solid #e3e9ed}
#card,QTextBrowser,QPlainTextEdit,QLineEdit,QComboBox{background:#fff;border:1px solid #dfe6ea;border-radius:12px;padding:10px}
#card{padding:0}
#hero{background:#103d3c;border-radius:17px}
#hero QLabel{color:#fff;background:transparent}
#hero #sub{color:#ade3d4}
#title{font-size:25px;font-weight:700}
#bold{font-size:16px;font-weight:600}
#sub{color:#637582;font-size:13px}
#badge{color:#087465;background:#dff5ee;padding:6px 10px;border-radius:7px;font-weight:600}
QPushButton{border-radius:8px;background:#eaf0f3;padding:10px 16px;font-weight:600}
QPushButton:hover{background:#dbe6ea}
QPushButton#nav{text-align:left;background:white;padding:13px}
QPushButton#nav:hover{background:#f2f6f7}
QPushButton#nav:checked{color:#087465;background:#def4ed}
QPushButton#go{background:#087465;color:white}
QPushButton#go:hover{background:#09594f}
QPushButton#light{background:#aff4d8;color:#10413a}
QPushButton#light:disabled{background:#315955;color:#c1d4d1}
QPushButton:disabled,QPushButton#go:disabled{background:#e6ebef;color:#84929e}
QProgressBar{height:6px;max-height:6px;background:#dbe5e9;border:none;border-radius:3px}
QProgressBar::chunk{background:#109783;border-radius:3px}
QTextBrowser{padding:18px;font-size:15px}
QComboBox{padding:7px}
"""
from PySide6.QtCore import QProcess,QProcessEnvironment
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEnginePage
from PySide6.QtNetwork import QLocalServer,QLocalSocket
from PySide6.QtGui import QFont
import ctypes
def findpython():
 return next((str(p) for p in [Path(os.environ['LOCALAPPDATA'])/'QwenDesk/pyenv/Scripts/python.exe',*[Path(x)/'python.exe' for x in os.get_exec_path() if 'windowsapps' not in x.lower()]] if p.is_file()),'')

def split(s):
 shell=ctypes.windll.shell32.CommandLineToArgvW
 shell.restype=ctypes.POINTER(ctypes.c_wchar_p)
 count=ctypes.c_int()
 args=shell('x '+s,ctypes.byref(count))
 try:return list(args[1:count.value])
 finally:ctypes.windll.kernel32.LocalFree(ctypes.cast(args,ctypes.c_void_p))
def browse(url):QDesktopServices.openUrl(QUrl(url))
def baseurl(url):
 return url.scheme()=='http' and url.host()=='127.0.0.1'
class Page(QWebEnginePage):
 def acceptNavigationRequest(self,url,kind,main):
  if not main or baseurl(url) or url.toString()=='about:blank':return True
  if kind==QWebEnginePage.NavigationTypeLinkClicked and url.scheme()=='https':browse(url.toString())
  return False
SCRIPT_HELP=json.loads(zlib.decompress(base64.b64decode(b'eJzNWt1z2zYS/1f28hJ7RpRip+em7pMTy46n/kqs5HpXZ3QQuRRRgwANgLaVtve33+wCpKjEopVOH6oHjUQCi8Vi97df+O1ZavQdWj8t8qk30/m8zp/tw7PaiTnuw9cvh9UCfkmKT/BLktyZVMwSo9WC/5ra51IhXHyYHJ2cjj9da+j7hBl+USH8lr/cHeQ7e4MZfd2+mr4Y+Nsd/t6dvhiI2ps/NiA3k3PUmRSa2akdJh7LKiGm+Ik2iRKfFxtQKk2GKtGiRDi7OByfTs8PzsZhz2hnxuEGNFylpE9K8ZB41M5YB1eXpyeT6dnBz9PJ+Pzq4v3VN1Fx8jN2SFyd/CdwlNlFYmu9AS1tIitJLq3zgTbTKNGLTHgBZ+PJweHB5GADapWV2ieuripjPWZBZo7JWSyNDzIvy8qaXzcRua+aQ9L44MMZVgpZv+B34DeV2kTymauEvQnLS+etUElubCn8JnOlEzOF7cTUlGWtpV8kaSE8K5QSfqPzR+1Rp5h4K7QjBtC6JEPtkGRVK3QbUMlJjefCY1JXCT5UQcB59SoRLrl99akdc3tztwE5L+wcfdTvTFqYHLw/Hk+mQcsPT94/SYOnfrrW1/pNAAcQUNTzudTzXKQI/B68AQHHx2enkJqyEl7OFAIZIk2sjJNeGi0UCDuvS9Te7dO6Ye6Xn0xaTL2xC4IjL6SWeh6HMt4Y22VgPf8WeWEidHIIWzKHRlO3iStTEU+BkaQYQJIUqKouAVeYe/CFdMBvSnSEkiB0BvggPU/sgOJyIj54K1IP/NQXCDwojP8CNXl8JXxBIry30iN48yNkmIta+X2YCYcZGA1SV7Ufwm85Iegf63d9L5WCGdLulUgxg1lgIWLvsOViYyRev5apfVV7CMYGCdQOIX+5Sw8gV0b4l7sDyHf2lg929gbryc2aobNmLBBH/OgdsQbMGykAs0cv1lPzaLWwiwGfF22EJFxZdGjvEFocg6PLV3CPcl54t54Y0TC+QHsvHYJDhalnsRZyXqDzSS4zVNIvYGcvmUkfdtvD3KJize04sc7boOzSAT5gWhOTRsNMziGOLEVaSB0JrPi9SIAOgrij5/xYyZkVdgH3Bf2rrEnRObKrLVLtvFY9ClWgBltrNkNTezA5lFgaEm0kBDdSKcy2A0PR7a4QIYZKYxHeH5yRRhJK1J4oCqWiHjmYYU5jyAyknq9naYvISQ2pcAi8Ft4JVQsyaBLbzJob1JGdR337eto80OQsPp4azTzEAStDpU4tEgvRDsIY6RdhygYBwXo2SvEAzTSpAUVaABP8kvYjYUI/VZ5QoQ3k4Hzr7PfjKKoYWqxMYQxj38+HL+K0SgndIuEA7qUv6PWTRyf0AjTeM5Kzva0JU9ZTyAxo40FkWSsgsu2C/I11PvK3FR074V8PrQCzjaZ8GRUBwFWFqcwDhDJMExjR1mtfGOsKSX4hTjN3aK3MelxS8Ii01uPR1PqZl3wCxMUSuZZzGse2Omdr/FChleRvhdqG9ygycCLHRmyMDGGiWjRH2Cf4e62MyMhqvYFMupshvDE6l3PWBE9GJz+jDYfLnmg9Neejo2rIYjaEiYnQJR3kKHxtcQALU4NGpAV6yMVzehsiAzhaxiYUBwSzltp5EoLJQawnpUwq1DIKGcKRsYAPoqwUcrTw+Od5XJpWnrweXZVGnZ7tJjvD718nJ9p5W6f++RDOjcd92qhICTrX06MgMGPmB+DQw9uj6eTip/E5oL6T1mg6VrgTVpKa04EsTN3jDlcEw0cVQ4EQsa8OHj+QikFZKy9LkwlFSP8rywO2woRttoQ76aTRPYDDKjqECZ0ohyaMJ/fG3pBPc6bESKMdetBD7nlYO3lOjjyXD220I7KMFaQJdTgsicb2+IcUopGAXwn7uhJoIzgWRcJyo7UzmbKz2TqbXG5DQUolXJ9SOayEFR7h+PjD0QBcLT2fGwmRVJ5msxLXSnh518N4ZkXuSUzwvPTVRqLoB6SuKJpsjMJhbYJkxg+pqjOEc3zw510eAystCufWlLTo+tVieQEzlsIQLoW0jDvxEIyFJpsj7egVZ2p0RmEJR3X1TElXQMh2GIwCa8KBvzcBj+IO2xSz57ArtIkSC7SA5QyzgHh8XN9wyO3Rxg26QtgMtoSSwu0HRraXUq/a2K3lKUi9n58Qz1mMadJ61qR3raMawqkRWQgQmUrDd/QCDbM9Adhju4gHB32SPUSsrhBvko/fDeAs5NxwSscG30FfNH+ibxRtexcOr3iZVd0L5tMVf2PbKwWBQOtfBVIovwzxKGZ03ljMIDdKmXsWcIENhz32w2QbAWxWS1hPrWWMvSsfDRfmyGE1wmqJAhHtS3/Cam4IJzk5kEGbFTSkTJ7LVAoF/2047jPdsjT6v20iQcodHX4Iu9nocOWRydfTa3hoUP8DZyMtI81yqF1texHFkpvWlIQQB5/RmiQTiyZK4ki+y1NvyhiY6cBUA2ktu1GNZrUHi7e1tCGIXXMEBkqha6HUgg6groLJddnhZNRG/dmggrSR7kgdoONResD0emVACw3hxEMqNHmUmkoQdOCPEnxKnANQ8gZhbsxc4agFsDmWpUhevnhRDuEwhOEkng1YA2GRU4C4zyyK76vSGQAckc7Tsyk/IBWpq/B7mV1x8Yr0ry9eYCKrc1kmZ2bcKHFko6nVdSZfEbi0K2Z4Wwvt5edGw6gEIRzXODox6npeXh/t7I2Odva6G7+9uesO4Y23gPhuAD8N4GOsczy+dXj308c+OKEpccEnq4rr6TSlruB82F0HCG7j7R8by8q49PBkNMFFBHBe6Ewoo5uoJFDdwuF8COOD49PxSxitp3V4pIQrtsEXwnOy4aC7yWWO5+q0ANFr9DELGkAhsww1J9yhChV8eGpqSuUMVKaiSAr7vXZ0Zs8G8EjvZlpXmfDY28KJY7qdnLxWin+kBaY35LBIBz7BLzzrBqm7cK05aHeplZVvszTXxTC0DWTGgknIwmSbmwb1ftspFwudXes5aiS9DMTm6KdcIJ1SsXNaWdzahrzWIcImG3u0LUUcjv5xfU1AJVmXUcfIt8EsLjRpb+Ws9hwl6IyGEnaUKMIhUKm01jQUCRwcI1rcO41FytLI40kNxmYBYYUWavE51tiojmpyCsOTpVya9ZcxBu+8suZOxqiuSzr4FdqvN6CUKMUwrSq4k4KHcjxJWQbaFT4k5aSUCF5rFj8luSt8DGkvFvN9KLyv3P5oNJe+qGfD1JSj+bxUibHzUbvgqKqVGu39sPuC5jVZayyTX+sEDrIMBBdw2ro/LXz9LNYinoGSztPI9xSaE09BfziupAx1pXnAfAb1f71oqjGD8LhTyRYRJ/83GqYiLXDUoTGKNBKYFLimgdnyoBQU4g6hEBnbVr/qBbvJiPYH/tk5Gd5POMX7L45e5suj7W1/NMbWmntoSQgFb48a0TzRp9ioRUHW3gGVxpSBn9N5cUk3GGwCpbihIpNFLrywuEKpghWfMni29TLQXgGQWC3kZ2y4zfNVARXCFRTKdCGNJTsljexpS389qAW1JOEGCZycX36YhAYH/b34MLn8MHmix9V8qBtJFtQ2fzN0KRyOr97wv/mtgON3T7ZKO9SwcjC+vPqGGQRX+OAThXruC3hzcT4Z/zyZno7Pjydvv4FOcM2N12IfHZxzU9rcpPfXoRe6XETm48Wbg9d/ZjbjJM+e/Pvyy+b6srvITcSojN4w8v2F3TpWkgEkMioKfU5YcWjdu5dcKiAlaNtkYbyJmgQAF0GzQoq/MrpVng5XV22AsxzXqtWj4+gtwVWsq7V6tyLUuTV1hVlyW6NdgPAedfCWItToKPp7xSZ4eirODnbh+xevY5U7KuUKufdnV6CNLQErtw8fHMIOJnvL+TssxosKNf/lVHL98e9g8s/O2hEoVjR7AEn6hXb3BGcxPaDuRSQDgcx+w5505IdlyrnW7ovvXvW0GaNEVqZ89+KHvW67qGs5A0jKR6ynZwEC1041eDSsfBF6wCzHNph8umK2DKja+Ljbdl4xyJ6S4WMd9WWMwFsekN9qEwbi7InELtQOkwD5FE6RQ65VW8/7So4dxlexYP1CQWZtf3mzpXrlQAcw4jrjUoJbbbfdVeWgyPOmIfSNTb8Vf2as6PNkndfdwPwb71Q9datqo5tUj9ylam5OfcMNKOjeTWKKJKTXB1ebbYJGx4OUGU+L2eTJ4Ubzva2dj12wJDXZBvzyGVA+unq5ZaVRcjk+msCpeX8AIhOVj9H/Evx747t2gaeNcc2iKXfX+uqwgaspS274qzN6myHmyQsNX8zstgWpwbnyciapl/6X+eC//Q2Yv9utF768wgXXPlfRexMlZKkZVmTkdI+Dk7O+vhC10kNbtql2/YV3Vv5mV0T+xOWODa5K3FMtqVHGzGj86poE3Ybo6VCuXpNo8fSbsCQcS8CRJbU1MgvDGEYGnfggwEpUQLbHJvvv70AU2KImSbyx4+jHI09cY8EMsx4TEamvm15BA21tFbipFnKfY8lcT1HNQa3bwGoAcnlKUeG7VSsWY4/V1bPlzro7XkJ3r3PrF1/Y8clhU19bbo/DNcmVL74NcyekoobRE9ca1ILgXT7GaugTdcVy3Q+xcq7JFKNmcn2zaSt2dKRRvd6AkuasqC2JdWsc71zAc4rteuI6rguMTuk7eTncTXY6Ny6iiX8VH9Cq9CxegAF+FgUTFejZH/8HWLHeLw==')))
class Window(QMainWindow):
 eventbus=Signal(str,object)
 def __init__(self):
  super().__init__()
  self.cfg=readjson(CFG);self.ins=readjson(INST);self.lang=self.cfg.get('lang',0)
  self.busy='';self.remote={};self.proc=None;self.ready=False;self.files=[];self.tasks=[]
  self.setWindowTitle('Qwen Desk 2.1');self.setWindowIcon(QIcon(str(Path(__file__).with_name('desk.ico'))))
  self.setMinimumSize(960,680);self.resize(1150,780)
  self.setStyleSheet(style+"""
QListWidget,QTableWidget{background:white;border:1px solid #dae5e7;border-radius:10px;outline:none;padding:5px}
QListWidget::item{padding:7px;border-radius:6px}
QListWidget::item:selected,QTableWidget::item:selected{background:#dff5ee;color:#06594b}
QHeaderView::section{background:#eff4f6;padding:7px;border:0}
QPlainTextEdit#term{background:#122c32;color:#dcf5ee;font-family:Consolas;font-size:14px}
QPushButton:disabled{background:#e1e9ec;color:#80929b}
""")
  self.eventbus.connect(self.handle)
  self.helpview=None;self.helpjob=None;self.tool=QProcess(self);self.tool.setProcessChannelMode(QProcess.MergedChannels)
  self.tool.readyReadStandardOutput.connect(self.output);self.tool.finished.connect(self.finished)
  self.tool.errorOccurred.connect(lambda e:self.console.appendPlainText(self.tool.errorString()))
  self.texts=[];self.labels=[];self.nav=[];self.pages=[];self.locks=[]
  root=QWidget();self.setCentralWidget(root);main=QHBoxLayout(root);main.setContentsMargins(0,0,0,0);main.setSpacing(0)
  side=self.box(main,'side',18);side.parentWidget().setFixedWidth(202)
  brand=self.row(side);self.lbl(brand,'').setPixmap(self.windowIcon().pixmap(35,35));self.lbl(brand,'Qwen Desk','bold');brand.addStretch()
  side.addSpacing(18)
  body=self.box(main,'page',23);main.setStretch(1,1)
  self.stack=QStackedWidget();body.addWidget(self.stack,1)
  for i,s in enumerate(['概览与更新|Overview','模型下载|Downloads','推理服务|Server','对话工作区|Llama Chat','工具箱|Tools','运行日志|Logs','设置|Settings']):
   b=self.btn(side,s,lambda i=i:self.go(i),'nav');b.setCheckable(True);self.nav.append(b)
   w=QWidget();l=QVBoxLayout(w);l.setContentsMargins(0,0,0,0);l.setSpacing(12);self.stack.addWidget(w);self.pages.append(l)
  side.addStretch();self.state=self.lbl(side,'','badge')
  lang=QComboBox();lang.addItems(['简体中文','English']);lang.setCurrentIndex(self.lang);lang.currentIndexChanged.connect(self.language);side.addWidget(lang)
  self.lbl(side,'DESK    /    2.1.0','sub')
  self.progress=QProgressBar();self.progress.setTextVisible(False);body.addWidget(self.progress);self.progress.hide()
  row=self.row(body);self.info=self.lbl(row,'','sub');self.info.setWordWrap(True);row.setStretch(0,1)
  self.pause=self.btn(row,'停止任务|Cancel task',lambda:self.stopjob.set());self.pause.hide()
  self.home();self.downloads();self.server();self.chat();self.tools();self.logs();self.settings()
  self.engines();self.scan();self.go(0);self.refresh()
  self.clock=QTimer(self);self.clock.timeout.connect(self.poll);self.clock.start(1200)
  self.timer=QTimer(self);self.timer.timeout.connect(self.auto);self.timer.start(21600000);QTimer.singleShot(300,self.auto)
 def t(self,s):return s.split('|')[self.lang] if '|' in s else s
 def box(self,l,name='card',p=14,h=False):
  w=QWidget();w.setObjectName(name);l.addWidget(w)
  layout=(QHBoxLayout if h else QVBoxLayout)(w);layout.setContentsMargins(p,p,p,p);layout.setSpacing(9);return layout
 def row(self,l):return self.box(l,'',0,True)
 def lbl(self,l,s,name=''):
  w=QLabel(self.t(s));w.setObjectName(name);w.setTextFormat(Qt.PlainText);w.setTextInteractionFlags(Qt.TextSelectableByMouse);l.addWidget(w)
  if '|' in s:self.texts.append((w,s))
  return w
 def btn(self,l,s,fn,name='',lock=False):
  b=QPushButton(self.t(s));b.setCursor(Qt.PointingHandCursor);b.setObjectName(name);b.clicked.connect(lambda:fn());l.addWidget(b)
  if '|' in s:self.texts.append((b,s))
  if lock:self.locks.append(b)
  return b
 def field(self,l,k,default=''):
  e=QLineEdit(str(self.cfg.get(k,default)));e.editingFinished.connect(lambda:self.save(k,e.text().strip()));l.addWidget(e,1);return e
 def flag(self,l,k,s,d=False):
  b=QCheckBox(self.t(s));b.setChecked(self.cfg.get(k,d));b.toggled.connect(lambda v:self.save(k,v));self.texts.append((b,s));l.addWidget(b);return b
 def go(self,i):
  self.stack.setCurrentIndex(i)
  if i==1 and not self.files and not self.busy:self.listfiles()
  for j,b in enumerate(self.nav):b.setChecked(i==j)
  if i==5:self.readlog()
 def language(self,i):
  self.lang=i;self.save('lang',i)
  for w,s in self.texts:w.setText(self.t(s))
  self.info.clear();self.refresh();self.describe();self.drawhelp()
 def save(self,k,v):self.cfg[k]=v;writejson(CFG,self.cfg)
 def alert(self,s):QMessageBox.information(self,'Qwen Desk',s)
 def confirm(self,s):
  m=QMessageBox(self);m.setWindowTitle('Qwen Desk');m.setTextFormat(Qt.PlainText);m.setText(s)
  yes=m.addButton(self.t('继续|Continue'),QMessageBox.AcceptRole);m.addButton(self.t('取消|Cancel'),QMessageBox.RejectRole);m.exec()
  return m.clickedButton()==yes
 def home(self):
  p=self.pages[0];r=self.row(p);self.lbl(r,'概览与更新|Overview','title');r.addStretch()
  self.btn(r,'检查更新|Check updates',self.check,'go',True)
  c=self.box(p,'hero',20);self.lbl(c,'FORK    /    SUNRISEZ                                         WINDOWS 11    •    x64','sub')
  r=self.row(c);self.lbl(r,'SunriseZ / llama.cpp','title');r.addStretch();self.btn(r,'打开仓库|Repository',lambda:browse(FORK),'light')
  self.head=self.lbl(c,'','sub');self.head.setWordWrap(True)
  self.versions={}
  for k,s,url,action,fn in [('f','Fork 源码与 CPU 引擎|Fork source and CPU engine',FORK+'/commits','同步并构建|Sync & build',self.build),('e','上游引擎   /   CUDA 12.4|Upstream   /   CUDA 12.4',GH,'安装或更新|Install / update',self.cuda),('m','Qwen4-35B-A3B   /   Uncensored',HF,'下载选项|Download options',lambda:self.go(1))]:
   r=self.box(p,'card',14,True);c=self.box(r,'',0);self.lbl(c,s,'bold');self.versions[k]=self.lbl(c,'','sub');r.setStretch(0,1)
   self.btn(r,'查看|View',lambda url=url:browse(url));self.btn(r,action,fn,'go',k!='m')
  r=self.row(p);self.btn(r,'仅同步源码|Sync source only',self.sync,'',True);self.btn(r,'打开源码|Open source',self.source);r.addStretch();self.btn(r,'选择引擎与模型  →|Configure server  →',lambda:self.go(2))
  self.summary=self.lbl(p,'','sub');self.summary.setWordWrap(True);p.addStretch()
 def downloads(self):
  p=self.pages[1];r=self.row(p);self.lbl(r,'模型下载|Downloads','title');r.addStretch()
  self.btn(r,'打开模型库|Open library',lambda:self.openfolder('library'))
  r=self.row(p);self.repo=self.field(r,'catalog',HF.split('.co/')[1]);self.btn(r,'读取文件|List files',self.listfiles,'go',True)
  r=self.row(p);self.filter=QLineEdit();self.filter.setPlaceholderText('GGUF   /   Q2_K, Q4_K_M, mmproj…');r.addWidget(self.filter,1);self.filter.textChanged.connect(self.filterfiles)
  self.btn(r,'选中推荐组合|Select Q2_K + PLE',self.recommended);self.btn(r,'清空|Clear',lambda:self.selectfiles([]))
  self.table=QTableWidget(0,2);self.table.setHorizontalHeaderLabels(['GGUF','GB']);self.table.verticalHeader().hide();self.table.horizontalHeader().setSectionResizeMode(0,QHeaderView.Stretch)
  self.table.setEditTriggers(QAbstractItemView.NoEditTriggers);self.table.itemChanged.connect(self.total);p.addWidget(self.table,1)
  self.lbl(p,'会自动补齐同组分片。其他模型请按仓库说明勾选 PLE 或 mmproj。|Split sets are completed automatically. Select any required PLE or mmproj separately.','sub').setWordWrap(True)
  r=self.row(p);self.size=self.lbl(r,'0 GB','bold');r.addStretch();self.btn(r,'下载或续传|Download / resume',self.fetchfiles,'go',True)
 def openfolder(self,n):
  f=ROOT/n;f.mkdir(parents=True,exist_ok=True);os.startfile(f)
 def server(self):
  p=self.pages[2];r=self.row(p);self.lbl(r,'推理服务|Inference server','title');r.addStretch();self.btn(r,'刷新|Refresh',lambda:(self.engines(),self.scan()))
  self.start=self.btn(r,'',self.toggle,'go')
  c=self.box(p);r=self.row(c);self.lbl(r,'引擎|Engine','bold');self.eng=QComboBox();r.addWidget(self.eng,1);self.eng.currentTextChanged.connect(self.choose)
  self.btn(r,'导入目录|Add folder',self.addengine)
  r=self.row(c);self.lbl(r,'模型|Model','bold');self.models=QComboBox();self.models.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon);r.addWidget(self.models,1);self.models.currentIndexChanged.connect(self.pick)
  self.btn(r,'本地 GGUF|Local GGUF',self.importmodel)
  self.router=self.flag(c,'router','路由模式，使用模型目录按需加载|Router mode · load from a directory on demand',True)
  r=self.row(c);self.directory=self.field(r,'modeldir',ROOT/'library');self.btn(r,'选择目录|Browse',lambda:self.pathfield(self.directory,'modeldir',True))
  c=self.box(p);r=self.row(c);self.lbl(r,'上下文|Context');self.ctx=self.field(r,'ctx','2048');self.lbl(r,'GPU 层数|GPU layers');self.ngl=self.field(r,'ngl','auto');self.lbl(r,'端口|Port');self.port=self.field(r,'port','8181')
  r=self.row(c);self.lbl(r,'PLE');self.ple=self.field(r,'ple');self.btn(r,'选择|Browse',lambda:self.pathfield(self.ple,'ple'))
  r=self.row(c);self.lbl(r,'mmproj');self.mm=self.field(r,'mm');self.btn(r,'选择|Browse',lambda:self.pathfield(self.mm,'mm'))
  self.lbl(c,'附加参数（如 --temp 0.7 --top-p 0.9）|Extra options (e.g. --temp 0.7 --top-p 0.9)','sub')
  self.extra=self.field(c,'extra')
  r=self.row(p);self.addr=self.lbl(r,'','sub');r.addStretch();self.btn(r,'参数帮助|All options',lambda:self.showtool('llama-server'))
  self.btn(r,'打开对话|Open chat',lambda:self.go(3));p.addStretch()
 def chat(self):
  p=self.pages[3];r=self.row(p);self.lbl(r,'对话工作区|Llama Chat','title');r.addStretch()
  self.btn(r,'推理服务|Server',lambda:self.go(2));self.btn(r,'重新加载|Reload',lambda:self.web.reload())
  self.btn(r,'浏览器打开|Browser',lambda:browse(self.url) if self.ready else self.go(2))
  self.placeholder=self.lbl(p,'启动服务后，这里会载入当前引擎自带的 Llama Chat。|Start the server to load the selected engine’s Llama Chat.','sub')
  self.web=QWebEngineView();self.web.setPage(Page(self.web));p.addWidget(self.web,1);self.web.hide()
  self.web.page().profile().downloadRequested.connect(self.export)
 def export(self,d):
  name=QFileDialog.getSaveFileName(self,'Export',d.downloadFileName())[0]
  if name:d.setDownloadDirectory(str(Path(name).parent));d.setDownloadFileName(Path(name).name);d.accept()
 def tools(self):
  p=self.pages[4];r=self.row(p);self.lbl(r,'工具箱|Tools','title');r.addStretch();self.toolengine=self.lbl(r,'','badge');self.btn(r,'Python 脚本|Python script',self.pyscript);self.btn(r,'切换引擎|Switch engine',lambda:self.go(2))
  r=self.row(p);p.setStretch(1,1)
  self.list=QListWidget();self.list.setFixedWidth(235);r.addWidget(self.list);self.list.currentTextChanged.connect(self.describe)
  col=self.box(r,'',0);r.setStretch(1,1)
  self.desc=self.lbl(col,'','bold');self.desc.setWordWrap(True)
  rr=self.row(col);self.btn(rr,'显示帮助|Help',lambda:self.execute(True));self.btn(rr,'插入模型|Insert model',self.insertmodel);self.btn(rr,'插入路径|File',self.insertpath)
  self.btn(rr,'运行|Run',self.execute,'go');self.btn(rr,'终止|Stop',self.killtool)
  self.args=QPlainTextEdit();self.args.setFixedHeight(80);self.args.setPlaceholderText('--help');col.addWidget(self.args)
  self.console=QPlainTextEdit();self.console.setObjectName('term');self.console.setReadOnly(True);self.console.setMaximumBlockCount(12000);col.addWidget(self.console,1)
  rr=self.row(col);self.stdin=QLineEdit();rr.addWidget(self.stdin,1);self.stdin.returnPressed.connect(self.writeinput)
  self.btn(rr,'发送|Send',self.writeinput);self.btn(rr,'查找|Find',self.findtext)
 def findtext(self):
  s,ok=QInputDialog.getText(self,self.t('查找|Find'),self.t('输入关键词或参数名|Text or option'))
  if ok and s and not self.console.find(s):self.console.moveCursor(QTextCursor.Start);self.console.find(s)
 def insertmodel(self):
  m=self.models.currentData()
  if m:self.args.insertPlainText(' "'+m+'" ')
 def insertpath(self):
  n=QFileDialog.getOpenFileName(self)[0]
  if n:self.args.insertPlainText(' "'+n+'" ')
 def describe(self,*a):
  if not self.list.currentItem():return
  name=self.list.currentItem().text()
  desc={'cli':'交互推理|Interactive inference','completion':'文本补全|Completion','bench':'性能测试|Benchmark','batched-bench':'批处理测试|Batched benchmark','server':'HTTP 服务与路由|HTTP server & router','quantize':'模型量化|Quantization','gguf-split':'拆分与合并|Split and merge GGUF','tokenize':'分词|Tokenize','mtmd-cli':'图像、音频与文本|Multimodal CLI','perplexity':'困惑度评估|Perplexity','imatrix':'重要性矩阵|Importance matrix','fit-params':'估算内存参数|Memory planning','tts':'语音合成|Speech synthesis','export-lora':'导出 LoRA|Export LoRA','cvector-generator':'控制向量|Control vectors','results':'结果分析|Results','ggml-rpc-server':'远程计算服务|RPC server','llama':'统一命令行|Unified CLI'}
  self.desc.setText(zhhelp.title(name) if not self.lang else self.t(desc.get(name.removeprefix('llama-'),Path(name).name)))
  if a and self.helpview is not None:self.helpview=None;self.console.clear()
  if a:self.args.clear()
 def pyscript(self):
  root=self.cfg.get('source','')
  if not root:return self.sync()
  name=QFileDialog.getOpenFileName(self,'Python',root,'Python (*.py)')[0]
  if not name:return
  self.list.addItem(name);self.list.setCurrentRow(self.list.count()-1)
 def showtool(self,n):
  self.go(4);items=self.list.findItems(n,Qt.MatchExactly)
  if items:self.list.setCurrentItem(items[0]);self.execute(True)
 def drawhelp(self):
  if not self.helpview:return
  name,raw=self.helpview
  k=zhhelp.short(name)
  if k in zhhelp.STATIC:txt=zhhelp.STATIC[k][self.lang]
  elif self.lang:txt=raw
  else:txt=zhhelp.translate(name,raw)
  self.console.setPlainText(txt)
  self.console.moveCursor(QTextCursor.Start)
  self.console.verticalScrollBar().setValue(0)
 def execute(self,help=False):
  if self.busy in ['build','cuda']:return
  if self.tool.state()!=QProcess.NotRunning:return self.alert(self.t('请先终止正在运行的工具。|Stop the active tool first.'))
  if not self.list.currentItem():return
  n=self.list.currentItem().text();args=['--help'] if help else split(self.args.toPlainText().replace('\n',' '))
  requested=help or args in (['--help'],['-h'],['--usage'])
  self.helpview=None;self.helpjob=None
  if help and (zhhelp.short(n) in zhhelp.STATIC or n.endswith('.py') and Path(n).stem in SCRIPT_HELP):
   self.helpview=(n,SCRIPT_HELP.get(Path(n).stem,''));self.drawhelp();return
  path=self.eng.currentData()
  cmd=Path(path)/(n+'.exe')
  if n.endswith('.py'):
   py=findpython()
   if not py:return self.alert(self.t('未找到系统 Python。|Python is unavailable.'))
   cmd=Path(py);args=[str(Path(self.cfg['source'])/n),*args]
  if (not help or n.endswith('.py')) and not self.confirm(self.t('以当前用户权限运行以下命令？|Run this command with your user permissions?')+'\n'+subprocess.list2cmdline([str(cmd),*args])):return
  if requested:self.helpjob=(n,bytearray())
  self.console.setPlainText('> '+subprocess.list2cmdline([n,*args])+'\n');self.tool.setWorkingDirectory(str(ROOT))
  self.tool.start(str(cmd),args)
 def killtool(self):
  if self.tool.state()!=QProcess.NotRunning:self.tool.kill();self.tool.waitForFinished(2000)
 def writeinput(self):
  if self.tool.state()==QProcess.Running:self.tool.write((self.stdin.text()+'\n').encode());self.stdin.clear()
 def output(self):
  data=bytes(self.tool.readAllStandardOutput())
  if self.helpjob is not None:self.helpjob[1].extend(data);return
  s=data.decode('utf8','replace')
  self.console.moveCursor(QTextCursor.End);self.console.insertPlainText(re.sub(r'\x1b\[[0-9;]*[a-zA-Z]','',s))
 def finished(self,code,status):
  self.output()
  if self.helpjob is not None:
   name,data=self.helpjob;self.helpjob=None
   raw=re.sub(r'\x1b\[[0-9;]*[a-zA-Z]','',data.decode('utf8','replace')).replace('\r','')
   if raw.strip() and (code==0 or re.search(r'usage:|--help|deprecated',raw,re.I)):
    self.helpview=(name,raw);self.drawhelp();return
   self.console.appendPlainText(raw)
  self.console.appendPlainText(self.t('退出代码 |Exit code ')+str(code))
 def logs(self):
  p=self.pages[5];r=self.row(p);self.lbl(r,'运行日志|Logs','title');r.addStretch()
  self.logtype=QComboBox();self.logtype.addItems(['server.log','build.log']);r.addWidget(self.logtype)
  self.btn(r,'重新读取|Reload',self.readlog);self.btn(r,'数据目录|Data folder',lambda:self.openfolder(''))
  self.log=QPlainTextEdit();self.log.setReadOnly(True);self.log.setObjectName('term');p.addWidget(self.log,1);self.logtype.currentIndexChanged.connect(self.readlog)
 def readlog(self):
  path=ROOT/self.logtype.currentText()
  if path.exists():
   with path.open('rb') as f:f.seek(max(0,path.stat().st_size-100000));s=f.read().decode('utf8','replace')
  else:s=self.t('暂无日志|No log yet')
  self.log.setPlainText(s);self.log.moveCursor(QTextCursor.End)
 def settings(self):
  p=self.pages[6];self.lbl(p,'设置|Settings','title')
  c=self.box(p);self.flag(c,'auto','启动时及每 6 小时检查更新|Check on launch and every 6 hours',True)
  self.lbl(c,'监测 Fork 默认分支、上游 CUDA 构建及推荐模型仓库。下载和构建需确认。|Tracks the fork, upstream CUDA and the recommended model. Downloads and builds require confirmation.','sub').setWordWrap(True)
  self.lbl(c,'桌面客户端发布仓库（可选）|Desktop app release repository (optional)','bold')
  r=self.row(c);self.apprepo=self.field(r,'repo');self.apprepo.setPlaceholderText('owner/repo   ·   v2.1.1');self.btn(r,'检查更新|Check updates',self.check,'go',True)
  self.lbl(c,'仅用于发布 Qwen Desk 的 GitHub Releases。Fork 的提交由概览页独立跟踪。|For Qwen Desk releases only. Fork commits are tracked separately.','sub').setWordWrap(True)
  c=self.box(p);self.lbl(c,'本地数据|Local data','bold');self.lbl(c,str(ROOT),'sub')
  self.lbl(c,'工具箱帮助跟随界面语言切换。内置 Llama Chat 和运行日志保留原文。同一端口的模型共用聊天存储。|Tool help follows the interface language. Llama Chat and logs retain their original text. Chat storage is shared on the same port.','sub').setWordWrap(True)
  self.btn(c,'打开目录|Open folder',lambda:self.openfolder(''));p.addStretch()
 def engines(self,selected=None):
  paths=sorted((ROOT/'engine').glob('*'),key=lambda p:p.stat().st_mtime,reverse=True)+[Path(v) for v in self.cfg.get('external',[])]
  self.eng.blockSignals(True);self.eng.clear()
  for f in paths:
   if (f/'llama-server.exe').is_file():self.eng.addItem(f.name,str(f))
  self.eng.setCurrentIndex(max(0,self.eng.findData(selected or self.cfg.get('active',''))));self.eng.blockSignals(False);self.choose()
 def choose(self,*a):
  folder=self.eng.currentData();self.list.clear();self.toolengine.setText(self.eng.currentText())
  if folder:
   self.save('active',folder);self.list.addItems(sorted(p.stem for p in Path(folder).glob('*.exe')));self.list.setCurrentRow(0)
   if self.cfg.get('source'):self.list.addItems(sorted(x.name for x in Path(self.cfg['source']).glob('convert*.py')))
  self.refresh()
 def addengine(self):
  path=QFileDialog.getExistingDirectory(self)
  if not path:return
  if not (Path(path)/'llama-server.exe').exists():return self.alert('llama-server.exe ?')
  self.save('external',list(set(self.cfg.get('external',[])+[path])));self.engines(path)
 def scan(self,sel=None):
  self.openlib=ROOT/'library';self.openlib.mkdir(exist_ok=True)
  paths=[p for d in [ROOT/'models',self.openlib] for p in d.rglob('*.gguf')]+[Path(s) for s in self.cfg.get('local',[])]
  self.models.blockSignals(True);self.models.clear()
  for f in sorted(set(paths)):
   if f.is_file() and not f.name.lower().startswith(('mmproj','ple-','mtp-')) and not re.search(r'-(?!00001)\d{5}-of-\d{5}\.gguf$',f.name):
    self.models.addItem(f.name+'  ·  '+f.parent.name,str(f));self.models.setItemData(self.models.count()-1,str(f),Qt.ToolTipRole)
  self.models.setCurrentIndex(max(0,self.models.findData(sel or self.cfg.get('model',''))));self.models.blockSignals(False);self.pick()
 def pick(self,*args):
  s=self.models.currentData()
  if s and self.cfg.get('model')!=s:
   self.save('model',s);f=Path(s);ple=f.parent/names[-1]
   val=str(ple) if f.name==names[0] and ple.exists() else ''
   self.ple.setText(val);self.save('ple',val);self.mm.clear();self.save('mm','')
  self.refresh()
 def importmodel(self):
  s=QFileDialog.getOpenFileName(self,'GGUF','','GGUF (*.gguf)')[0]
  if s:
   s=str(Path(s));self.save('local',list(set(self.cfg.get('local',[])+[s])));self.router.setChecked(False);self.scan(s)
 def pathfield(self,w,k,folder=False):
  s=QFileDialog.getExistingDirectory(self) if folder else QFileDialog.getOpenFileName(self,'GGUF','','GGUF (*.gguf)')[0]
  if s:w.setText(s);self.save(k,s)
 def listfiles(self):
  repo=self.repo.text().strip();self.job('list',lambda:catalog(repo))
 def recommended(self):
  if not self.files or self.repoid!=HF.split('.co/')[1]:
   self.repo.setText(HF.split('.co/')[1]);self.save('catalog',self.repo.text());self.listfiles();return
  self.selectfiles(names)
 def selectfiles(self,chosen):
  self.table.blockSignals(True)
  for i,f in enumerate(self.files):self.table.item(i,0).setCheckState(Qt.Checked if f[0] in chosen else Qt.Unchecked)
  self.table.blockSignals(False);self.total()
 def filterfiles(self):
  for i,f in enumerate(self.files):self.table.setRowHidden(i,self.filter.text().lower() not in f[0].lower())
 def total(self,*args):
  selected=[f for i,f in enumerate(self.files) if self.table.item(i,0).checkState()==Qt.Checked]
  key=lambda n:re.sub(r'-\d{5}-of-', '-set-of-',n)
  groups={key(f[0]) for f in selected}
  self.selected=[f for f in self.files if key(f[0]) in groups]
  if self.repoid==HF.split('.co/')[1] and any(f[0] in names[:3] for f in self.selected):
   self.selected+=[f for f in self.files if f[0]==names[3] and f not in self.selected]
  self.bytes=sum(f[3] for f in self.selected)
  self.size.setText(f'{len(self.selected)} GGUF    /    {self.bytes/1e9:.2f} GB')
 def fetchfiles(self):
  if not self.files or not self.selected:return self.alert(self.t('请读取仓库并勾选文件。|List files and select a model.'))
  files=self.selected.copy();repo=self.repoid;rev=self.rev
  if self.repo.text().strip().removeprefix('https://huggingface.co/').strip('/')!=repo:return self.alert(self.t('仓库已更改，请重新读取。|Repository changed. Refresh the list.'))
  if not self.confirm(repo+'\n'+self.size.text()+'\n'+'\n'.join(f[0] for f in files[:8])):return
  self.table.setEnabled(False);self.job('download',lambda:acquire(repo,rev,files,self.report,self.stopjob))
 def auto(self):
  if self.cfg.get('auto',True) and not self.busy:self.check()
 def job(self,k,fn):
  if self.busy:return
  self.busy=k;self.stopjob=threading.Event();self.refresh()
  def worker():
   try:self.eventbus.emit(k,fn())
   except Exception as e:self.eventbus.emit('failure',(str(e).split('?')[0][:320],isinstance(e,InterruptedError)))
  threading.Thread(target=worker,daemon=True).start()
 def report(self,*data):self.eventbus.emit('progress',data)
 def check(self):
  repo=self.apprepo.text().strip()
  def fetch():
   hits={};errors=[]
   for key,f in [('f',forkhead),('e',engine),('m',model)]+([('a',lambda:apprelease(repo))] if repo else []):
    try:hits[key]=f()
    except Exception as e:errors.append({'f':'Fork','e':'CUDA','m':'Hugging Face','a':'Desktop'}[key]+' / '+type(e).__name__)
   return hits,errors
  self.job('check',fetch)
 def sync(self):
  if 'f' not in self.remote:return self.check()
  sha=self.remote['f'][0]
  if self.confirm(self.t('下载独立源码快照？|Download a separate source snapshot?')+'\n'+sha):self.job('sync',lambda:snapshot(sha,self.report,self.stopjob))
 def source(self):
  path=Path(self.cfg.get('source',''))
  if self.cfg.get('source') and path.is_dir():os.startfile(path)
  else:self.sync()
 def build(self):
  if 'f' not in self.remote:return self.check()
  sha=self.remote['f'][0]
  if self.proc or self.tool.state()!=QProcess.NotRunning:return self.alert(self.t('请先停止服务和工具。|Stop the server and tools first.'))
  if self.confirm(self.t('下载源码和编译工具，执行该提交的构建脚本并切换至 CPU 版？不会推送到远程。|Download source and build tools, run the build scripts and switch to CPU? No remote changes.')+'\nSunriseZ/llama.cpp   '+sha):self.job('build',lambda:buildfork(sha,self.report,self.stopjob))
 def cuda(self):
  if 'e' not in self.remote:return self.check()
  release=self.remote['e']
  if self.proc or self.tool.state()!=QProcess.NotRunning:return self.alert(self.t('请先停止服务和工具。|Stop the server and tools first.'))
  if (ROOT/'engine'/release[0]/'llama-server.exe').exists():self.engines(str(ROOT/'engine'/release[0]));self.go(2);return
  if self.confirm(self.t('安装上游 CUDA 构建？|Install upstream CUDA build?')+' '+release[0]):self.job('cuda',lambda:install('e',release,self.report,self.stopjob))
 def handle(self,k,v):
  t=self.t
  if k=='progress':
   op,n,val=v;self.progress.show();self.progress.setValue(val);self.info.setText(t({'verify':'校验|Verifying','download':'下载|Downloading','build':'编译|Building'}[op])+'   '+n[-90:]);return
  self.busy='';self.table.setEnabled(True);self.progress.hide();self.refresh()
  if k=='failure':
   self.info.setText(t('已停止，可重新开始|Stopped. You can resume.' if v[1] else '操作失败|Operation failed'))
   if not v[1]:self.alert(v[0])
   return
  self.info.setText(t('完成|Complete')+'   '+time.strftime('%H:%M'))
  if k=='check':
   self.remote,errors=v;updates=[]
   for key,title,old in [('f','SunriseZ',self.cfg.get('fork')),('e','CUDA',self.ins.get('e')),('m','Qwen4',self.cfg.get('downloadrev'))]:
    if key not in self.remote:continue
    tag=self.remote[key][0];old=old or self.cfg.get('seen'+key)
    if old and old!=tag and (key!='e' or int(old[1:])<int(tag[1:])):updates.append(f'{title}    {old[:10]} → {tag[:10]}')
    self.save('seen'+key,tag)
   self.summary.setText(t('最后检查  |Last check  ')+time.strftime('%H:%M:%S')+'    '+'   '.join(errors))
   if 'a' in self.remote:
    tag,url=self.remote['a']
    if tuple(map(int,tag.lstrip('v').split('.')))>tuple(map(int,VERSION.split('.'))) and self.confirm(t('客户端有更新，打开发布页？|Desktop update available. Open release page?')+' '+tag):browse(url)
   self.refresh()
   if updates:self.go(0);self.alert(t('发现仓库更新|Repository updates available')+'\n\n'+'\n'.join(updates))
  elif k=='sync':self.save('source',str(v));self.save('snapshot',v.name[-40:]);self.choose();self.refresh()
  elif k in ['build','cuda']:
   if k=='build':
    sha=(ROOT/'engine'/v/'revision.txt').read_text();self.save('fork',sha);self.save('snapshot',sha);self.save('source',str(ROOT/'sources'/('llama.cpp-'+sha)))
   else:self.ins['e']=v;writejson(INST,self.ins)
   self.engines(str(ROOT/'engine'/v));self.refresh()
  elif k=='list':
   self.repoid,self.rev,self.files=v;self.table.blockSignals(True);self.table.setRowCount(len(self.files))
   for i,(n,url,h,size) in enumerate(self.files):
    it=QTableWidgetItem(n);it.setToolTip(n+'\nSHA256  '+h);it.setCheckState(Qt.Unchecked);self.table.setItem(i,0,it);self.table.setItem(i,1,QTableWidgetItem(f'{size/1e9:.3f}'))
   self.table.blockSignals(False);self.filterfiles();self.total()
   if self.repoid==HF.split('.co/')[1]:self.selectfiles(names)
   if not self.files:self.alert(t('没有可校验的 GGUF 文件。|No GGUF files with SHA-256 metadata.'))
  elif k=='download':
   if self.repoid==HF.split('.co/')[1]:self.save('downloadrev',self.rev)
   first=next((str(Path(v)/f[0]) for f in self.selected if not Path(f[0]).name.lower().startswith(('mmproj','ple-','mtp-'))),None)
   self.router.setChecked(False);self.scan(first);self.go(2)
 def refresh(self):
  t=self.t
  for b in self.locks:b.setEnabled(not self.busy)
  self.pause.setVisible(self.busy in ['sync','download','build','cuda'])
  if self.busy:self.info.setText(t('检查版本中…|Checking versions…' if self.busy=='check' else '正在处理…|Working…'))
  elif not self.info.text():self.info.setText(t('本地运行  ·  |Local  ·  ')+f'{shutil.disk_usage(ROOT).free/1e9:.1f} GB '+t('可用|free'))
  self.state.setText(t('●  服务运行中|●  Running' if self.ready else '●  启动中|●  Starting' if self.proc else '○  服务未启动|○  Stopped'))
  self.head.setText(t('源码快照  |Source  ')+self.cfg.get('snapshot','—')[:10]+'      /      '+t('当前引擎  |Active engine  ')+self.eng.currentText())
  for key,old in [('f',self.cfg.get('fork')),('e',self.ins.get('e')),('m',self.cfg.get('downloadrev'))]:
   new=self.remote.get(key,('—',))[0];self.versions[key].setText(t('本地  |Local  ')+(old or '—')[:10]+t('     仓库  |     Remote  ')+new[:10])
  self.start.setText(t('停止服务|Stop server' if self.proc else '启动服务|Start server'));self.start.setEnabled(bool(self.proc or self.eng.currentData() and self.busy not in ['build','cuda']))
  self.addr.setText(self.url+'/v1' if self.proc else '127.0.0.1    ·    OpenAI API')
  self.eng.setEnabled(not self.proc);self.models.setEnabled(not self.proc)
  self.web.setVisible(self.ready);self.placeholder.setVisible(not self.ready)
 def toggle(self):
  if self.proc:return self.stop()
  t=self.t;folder=self.eng.currentData()
  if not folder:return
  try:
   port=int(self.port.text());ctx=int(self.ctx.text())
   if not 1<=port<=65535 or ctx<0:raise ValueError('Port / context')
   with socket.socket() as sock:sock.bind(('127.0.0.1',port))
   args=['-c',str(ctx),'-ngl',self.ngl.text(),'-b','128','-ub','64','-np','1','--jinja']
   if self.router.isChecked():
    d=Path(self.directory.text())
    if not d.is_dir():raise ValueError(str(d))
    args+=['--models-dir',str(d)]
   else:
    m=self.models.currentData()
    if not m or not Path(m).exists():return self.alert(t('请选择模型或启用路由模式。|Select a model or enable router mode.'))
    args+=['-m',m]
    for flag,w in [('--shard',self.ple),('--mmproj',self.mm)]:
     if w.text():args+=[flag,w.text()]
   extra=split(self.extra.text())
   if any(s.split('=')[0] in ['--host','--port','--bind','--path','--ssl-key-file','--ssl-cert-file'] for s in extra):raise ValueError('Use Tools for custom networking')
   if extra and not self.confirm(t('确认使用以下参数启动服务？|Start with these extra options?')+'\n'+self.extra.text()):return
   self.url=f'http://127.0.0.1:{port}';args+=extra+['--cors-origins','localhost','--host','127.0.0.1','--port',str(port)]
   with (ROOT/'server.log').open('wb') as log:self.proc=subprocess.Popen([Path(folder)/'llama-server.exe',*args],cwd=folder,stdout=log,stderr=log,creationflags=0x08000000)
   self.started=time.time();self.refresh()
  except Exception as e:self.alert(str(e))
 def stop(self):
  if self.proc and self.proc.poll()==None:
   self.proc.terminate()
   try:self.proc.wait(2)
   except subprocess.TimeoutExpired:self.proc.kill()
  self.proc=None;self.ready=False;self.web.setUrl(QUrl('about:blank'));self.refresh()
 def poll(self):
  if self.stack.currentIndex()==5 and (self.proc or self.busy=='build'):self.readlog()
  if not self.proc:return
  if self.proc.poll()!=None or (not self.ready and time.time()-self.started>600):
   self.stop();self.go(5);self.alert(self.t('服务退出或超时，请查看日志。|Server stopped or timed out. Check logs.'));return
  if not self.ready:
   try:
    with requests.Session() as session:
     session.trust_env=False
     if session.get(self.url+'/health',timeout=.25).status_code==200:
      self.ready=True;self.refresh();self.web.load(QUrl(self.url));self.go(3)
   except requests.RequestException:pass
 def closeEvent(self,e):
  if self.busy in ['sync','build','cuda','download']:
   self.stopjob.set();self.info.setText(self.t('请等待任务停止后关闭。|Wait for the task to stop before closing.'));e.ignore();return
  self.stop();self.killtool();e.accept()
if __name__=='__main__':
 a=QApplication(sys.argv);a.setApplicationName('QwenDesk2')
 name='QwenDesk21-'+os.environ['USERNAME'];sock=QLocalSocket();sock.connectToServer(name)
 if sock.waitForConnected(200):sys.exit(0)
 srv=QLocalServer();srv.listen(name)
 w=Window();srv.newConnection.connect(lambda:(srv.nextPendingConnection().deleteLater(),w.showNormal(),w.raise_(),w.activateWindow()))
 w.show();sys.exit(a.exec())
