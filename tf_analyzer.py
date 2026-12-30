#!/usr/bin/env python3
import os, time, random, sys
def test(path, size_mb=100):
    data=os.urandom(1024*1024)
    t=time.time()
    with open(path,'wb') as f:
        for _ in range(size_mb): f.write(data)
        f.flush(); os.fsync(f.fileno())
    w=size_mb/(time.time()-t)
    t=time.time()
    with open(path,'rb') as f:
        while f.read(1024*1024): pass
    r=size_mb/(time.time()-t)
    os.remove(path)
    return r,w
if __name__=='__main__':
    p=sys.argv[1] if len(sys.argv)>1 else 'test.bin'
    r,w=test(p)
    print(f"读取 {r:.1f} MB/s  写入 {w:.1f} MB/s")
    print("等级:", "U3/V30" if w>=30 else "U1/V10" if w>=10 else "Class10以下")
