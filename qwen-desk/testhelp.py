from desk import *
import tempfile
a=QApplication([])
Window.save=lambda *args:None
Window.auto=lambda *args:None
w=Window()
w.show();w.go(4)
def wait(fn):
 end=time.time()+8
 while not fn():
  a.processEvents();time.sleep(.012)
  if time.time()>end:raise TimeoutError()
def pump():
 for i in range(4):a.processEvents()
w.alert=lambda s:print('WARN',s)
n=0
for j in range(w.eng.count()):
 w.eng.setCurrentIndex(j)
 print(w.eng.currentText(),w.list.count())
 for i in range(w.list.count()):
  w.list.setCurrentRow(i);tool=w.list.currentItem().text()
  w.language(0);w.execute(True)
  wait(lambda:w.tool.state()==QProcess.NotRunning)
  pump()
  zh=w.console.toPlainText()
  if not re.search('[一-鿿]',zh) or '新参数' in zh or '以下为原始输出' in zh:print('CHECK',tool,zh[:100])
  if tool=='llama-server':
   assert '--ctx-size' in zh and '上下文长度' in zh and '--gpu-layers' in zh
   w.grab().save('help_zh.png')
  w.language(1);pump()
  en=w.console.toPlainText()
  assert en.strip() and en!=zh,(tool,en[:100])
  if tool=='llama-server':
   assert 'common params' in en
   w.grab().save('help_en.png')
  w.language(0);assert w.console.toPlainText()==zh,tool
  n+=1
print('OK',n)
w.close()
