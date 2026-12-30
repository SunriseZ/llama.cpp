from desk import *
a=QApplication([])
Window.save=lambda *args:None
Window.auto=lambda *args:None
w=Window();w.show();w.go(4)
lang=next(c for c in w.findChildren(QComboBox) if c.itemText(0)=='简体中文')
lang.setCurrentIndex(0)
w.showtool('llama-server')
while w.tool.state()!=QProcess.NotRunning:a.processEvents();time.sleep(.02)
def pump():
 for i in range(5):a.processEvents()
pump();assert '通用参数' in w.console.toPlainText()
w.args.setPlainText('-c 2048 --port 8181')
lang.setCurrentIndex(1);pump()
assert 'common params' in w.console.toPlainText()
assert w.args.toPlainText()=='-c 2048 --port 8181'
w.grab().save('real_en.png')
lang.setCurrentIndex(0);pump()
assert '通用参数' in w.console.toPlainText()
w.grab().save('real_zh.png')
w.confirm=lambda s:True
w.args.setPlainText('--version');w.execute()
while w.tool.state()!=QProcess.NotRunning:a.processEvents();time.sleep(.02)
pump();result=w.console.toPlainText();lang.setCurrentIndex(1)
assert result==w.console.toPlainText() and 'version:' in result
print('OK • dropdown, arguments and raw log')
w.close()
