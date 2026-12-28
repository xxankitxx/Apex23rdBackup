@echo off
rem How cmd.exe stores the value when the switch is typed in front of the start command on one line.
set APEX_THREAD_BOOST=0 && set APEX_SHADOW24=0 && py -3.13 -B -c "import os; print('APEX_THREAD_BOOST =', repr(os.environ.get('APEX_THREAD_BOOST')), '| APEX_SHADOW24 =', repr(os.environ.get('APEX_SHADOW24'))); print('thread boost switched off:', os.environ.get('APEX_THREAD_BOOST') == '0', '| shadow 24 switched off:', not (os.environ.get('APEX_SHADOW24', '1') != '0'))"
