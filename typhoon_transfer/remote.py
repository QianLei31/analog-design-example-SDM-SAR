"""Typhoon transport using the installed skill's opaque SSH identity selection.
No credentials are copied into the project or into archives.
"""
import argparse,subprocess,sys,shlex
from pathlib import Path
sys.path.insert(0,r'C:/Users/ql/.codex/skills/virtuoso-typhoon/scripts')
import typhoon_bridge as bridge

def exec_script(script,timeout=120):
    command=['ssh',*bridge.ssh_identity_args(),'-o','BatchMode=yes','-o','ConnectTimeout=8',
             '-p',bridge.PORT,f'{bridge.USER}@{bridge.HOST}','bash --noprofile --norc -s']
    result=subprocess.run(command,input=script.replace('\r\n','\n').encode('utf-8'),capture_output=True,timeout=timeout)
    return subprocess.CompletedProcess(command,result.returncode,result.stdout.decode('utf-8','replace'),result.stderr.decode('utf-8','replace'))

def copy_file(source,destination,upload=True):
    remote=f'{bridge.USER}@{bridge.HOST}:'
    command=['scp',*bridge.ssh_identity_args(),'-o','BatchMode=yes','-o','ConnectTimeout=8','-P',bridge.PORT]
    command += [str(source),remote+str(destination)] if upload else [remote+str(source),str(destination)]
    return subprocess.run(command,capture_output=True,text=True,timeout=600)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['exec','put','get']);p.add_argument('source');p.add_argument('destination',nargs='?');p.add_argument('--timeout',type=int,default=120);a=p.parse_args()
    result=exec_script(Path(a.source).read_text(encoding='utf-8'),a.timeout) if a.action=='exec' else copy_file(a.source,a.destination,a.action=='put')
    print(result.stdout,end='');print(result.stderr,end='',file=sys.stderr);sys.exit(result.returncode)
