import zlib,struct
def read(p):
    d=open(p,'rb').read(); i=8; z=b''
    while i<len(d):
        n,t=struct.unpack('>I4s',d[i:i+8]); c=d[i+8:i+8+n]; i+=12+n
        if t==b'IHDR': w,h,bd,ct=struct.unpack('>IIBB',c[:10])
        if t==b'IDAT': z+=c
    b={6:4,2:3}[ct]; raw=zlib.decompress(z); s=w*b; prev=bytearray(s); rows=[]
    for y in range(h):
        f=raw[y*(s+1)]; r=bytearray(raw[y*(s+1)+1:(y+1)*(s+1)])
        for x in range(s):
            a=r[x-b] if x>=b else 0; u=prev[x]; c=prev[x-b] if x>=b else 0
            if f==1:r[x]=(r[x]+a)&255
            elif f==2:r[x]=(r[x]+u)&255
            elif f==3:r[x]=(r[x]+(a+u)//2)&255
            elif f==4:
                q=a+u-c; pa,pb,pc=abs(q-a),abs(q-u),abs(q-c); r[x]=(r[x]+(a if pa<=pb and pa<=pc else u if pb<=pc else c))&255
        rows.append(r); prev=r
    return w,h,lambda x,y:tuple(rows[y][x*b:x*b+b])+((255,) if b==3 else ())
def write(p,w,h,get):
    raw=b''.join(b'\0'+b''.join(bytes(get(x,y)) for x in range(w)) for y in range(h))
    ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(p,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>2I5B',w,h,8,6,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
