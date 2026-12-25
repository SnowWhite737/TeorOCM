import ctypes,os,struct,subprocess
from pathlib import Path
from PIL import Image
ctypes.windll.kernel32.SetErrorMode(3)
os.environ['PATH']=r'C:\Program Files (x86)\Embarcadero\Studio\23.0\bin;'+os.environ['PATH']
os.chdir('build/applications')
for i in range(22):
 f=Path('frame.rgba')
 f.unlink(missing_ok=True)
 try:
  r=subprocess.run([str(Path('ndSandbox.exe').resolve())],env=dict(os.environ,LAB5_SCENE=str(i),LAB5_CAPTURE='1'),timeout=120)
  print(i,r.returncode,f.exists(),flush=True)
  if f.exists():
   d=f.read_bytes()
   im=Image.frombytes('RGBA',struct.unpack('<ii',d[:8]),d[8:]).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB')
   im.save(f'../scene{i}.png')
 except subprocess.TimeoutExpired: print(i,'timeout',flush=True)
