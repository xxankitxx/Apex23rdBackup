@echo off
cd /d D:\ApexOptions\research\audit213\sched_v
set APEX_PORT=9499
set "APEX_DATA=D:\ApexOptions\research\audit213\sched_v\data"
echo == chained
set APEX_SHADOW24=0 && set APEX_THREAD_BOOST=0 && py -3.13 -B v1.py
echo == quoted
set "APEX_SHADOW24=0" && set "APEX_THREAD_BOOST=0" && py -3.13 -B v1.py
