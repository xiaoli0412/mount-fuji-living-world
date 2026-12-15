"""Single CPU Blender slot; identical lock inode as the prior project. No Blender writes outside the slot."""
import argparse, datetime as dt, fcntl, json, os, pathlib, subprocess, sys, time
here=pathlib.Path(__file__).resolve().parent
root=here.parent
exe=root/'tools/blender-4.5.17-linux-x64/blender'
mutex=root/'.serial-render.lock'
pace=here/'render-slot.jsonl'
p=argparse.ArgumentParser()
p.add_argument('job')
p.add_argument('--wait',type=float,default=90)
p.add_argument('blender',nargs=argparse.REMAINDER)
a=p.parse_args()
cmd=a.blender[1:] if a.blender and a.blender[0]=='--' else a.blender
if not cmd or cmd[0] not in ('--version','-b','--background'):p.error('Use Blender --version or background mode')
now=lambda:dt.datetime.now().astimezone().isoformat(timespec='milliseconds')
def holders():
    ident=mutex.stat()
    key=(os.major(ident.st_dev),os.minor(ident.st_dev),ident.st_ino)
    results=[]
    for l in pathlib.Path('/proc/locks').read_text().splitlines():
        c=l.split()
        if len(c)<8 or c[1]=='->':continue
        try:
            i,j,k=c[5].split(':')
            if (int(i,16),int(j,16),int(k))==key:results.append({'pid':int(c[4]),'mode':c[3]})
        except (ValueError,IndexError):
            pass
    return results
def log(event,**kwargs):
    b=json.dumps(dict(time=now(),event=event,job=a.job,scheduler_pid=os.getpid(),**kwargs),ensure_ascii=False)
    with open(pace,'a',encoding='utf-8') as f:f.write(b+'\n')
start=time.monotonic()
with open(mutex,'a+') as lock:
    log('requested')
    waiting=False; last=0
    while True:
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);break
        except BlockingIOError:
            t=time.monotonic()-start
            if not waiting or t-last>=10:
                log('waiting',blocker='shared Blender slot',observed=holders(),wait_s=round(t,3))
                waiting=True;last=t
            if t>=a.wait:
                log('timed_out',observed=holders(),wait_s=round(t,3))
                sys.exit(75)
            time.sleep(.35)
    log('acquired',wait_s=round(time.monotonic()-start,3))
    t=time.monotonic()
    exitcode=None
    try:
        with subprocess.Popen([str(exe),*cmd],cwd=root,close_fds=True) as child:
            log('started',blender_pid=child.pid)
            try:exitcode=child.wait()
            except KeyboardInterrupt:
                child.terminate()
                try:child.wait(timeout=5)
                except subprocess.TimeoutExpired:child.kill();child.wait()
                exitcode=130
    finally:
        log('released',elapsed_s=round(time.monotonic()-t,3),exit_code=exitcode)
        fcntl.flock(lock,fcntl.LOCK_UN)
    sys.exit(exitcode or 0)
