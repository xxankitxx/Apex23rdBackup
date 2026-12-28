import sys, importlib.metadata as md
import engineio
print(sys.executable)
print('python', sys.version.split()[0], 'python-engineio', md.version('python-engineio'),
      'read loop hook callable:', callable(getattr(engineio.Client, '_read_loop_websocket', None)))
for name in ('psutil', 'orjson'):
    try:
        m = __import__(name)
        extra = ''
        if name == 'psutil':
            extra = 'nice() type ' + type(m.Process().nice()).__name__
        if name == 'orjson':
            extra = 'Fragment ' + str(hasattr(m, 'Fragment'))
        print(name, md.version(name), extra)
    except Exception as e:
        print(name, 'MISSING', type(e).__name__, e)
