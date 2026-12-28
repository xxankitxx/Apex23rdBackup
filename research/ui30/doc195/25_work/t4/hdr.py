import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes
_k=ctypes.windll.kernel32; _k.GetCurrentProcess.restype=ctypes.c_void_p; _k.SetPriorityClass.argtypes=[ctypes.c_void_p,ctypes.c_ulong]
_k.SetPriorityClass(_k.GetCurrentProcess(),0x4000)
