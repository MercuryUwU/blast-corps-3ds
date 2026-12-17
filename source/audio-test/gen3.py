import struct,random,sys
seed=int(sys.argv[1]); out=sys.argv[2]
random.seed(seed)
MEM=16*1024*1024
rd=bytearray(MEM)
rom=open('/tmp/w/bc/baserom.us.v11.decompressed.z64','rb').read()
def wb(a,v): rd[(a&0xFFFFFF)^3]=v&0xff
def ww(a,v): struct.pack_into('<I',rd,a&0xFFFFFC,v&0xffffffff)
def wbytes(a,bs):
    for i,b in enumerate(bs): wb(a+i,b)
UDATA=0x100000
wbytes(UDATA, rom[0x8CA3D0:0x8CA3D0+0x800])
LIST=0x200000; cmds=[]
def c(w0,w1): cmds.append((w0&0xffffffff,w1&0xffffffff))
W=0x300000
# sample/state areas
for a in range(W, W+0x40000): wb(a, random.randrange(256))
# codebook: moderate int16
book=W+0x50000
for i in range(0,0x100,2):
    v=random.randint(-3000,3000)&0xffff; wb(book+i,v>>8); wb(book+i+1,v)
states=W+0x60000
for a in range(states, states+0x2000): wb(a,0)
outbuf=W+0x70000
c(7<<24, (0<<24)|0)  # segment 0 = 0
N=0x140
DEC_IN,DEC_OUT,RES_OUT,TMP2=0,0x140,0,0x280
ML,MR,AL,AR=0x440,0x580,0x6c0,0x800
c(2<<24|ML, N*2) ; c(2<<24|AL, N*2)
for v in range(4):
    st=states+v*0x200
    init = 1 if random.random()<0.5 else 0
    c(11<<24|0x80, book)  # loadadpcm 0x80 bytes (order 2 x 4 pred)
    nbytes=random.choice([0x60,0x90,0xa8])
    samp=W+random.randrange(0,0x30000)&~7
    c(8<<24|DEC_IN, (DEC_OUT<<16)|N)
    c(8<<24|DEC_IN, (DEC_OUT<<16)|N)
    c(4<<24, samp)  # loadbuff (uses in & count)
    c(1<<24|(init<<16), st)  # adpcm
    pitch=random.randint(0x4000,0xFFFF)
    c(8<<24|DEC_OUT, (RES_OUT<<16)|N)
    c(5<<24|(init<<16)|(pitch>>1), st+0x40)  # resample (pitch Q1.15? )
    c(8<<24|RES_OUT, (ML<<16)|N)
    c(8<<24|(8<<16)|MR, (AL<<16)|AR)
    if init:
        c(9<<24|((4|2)<<16)|random.randint(0,0x7fff), 0)
        c(9<<24|((4|0)<<16)|random.randint(0,0x7fff), 0)
        c(9<<24|((0|2)<<16)|random.randint(0,0x7fff), random.randint(0xE000,0x12000))
        c(9<<24|((0|0)<<16)|random.randint(0,0x7fff), random.randint(0xE000,0x12000))
        c(9<<24|((8)<<16)|random.randint(0,0x7fff), random.randint(0,0x7fff))
    if not init:
        es=st+0x80
        def wh(a,v): wb(a,(v>>8)&0xff); wb(a+1,v&0xff)
        for k in range(8):
            wh(es+2*k, random.randint(0,0x7fff)); wh(es+0x10+2*k, random.randint(0,0xffff))
            wh(es+0x20+2*k, random.randint(0,0x7fff)); wh(es+0x30+2*k, random.randint(0,0xffff))
        prm=[random.randint(0,0x7fff), random.choice([0,0,1,0xffff]), random.randint(0,0xffff), random.randint(0,0x7fff), random.choice([0,0,1,0xffff]), random.randint(0,0xffff), random.randint(0,0x7fff), random.randint(0,0x7fff)]
        for k in range(8): wh(es+0x40+2*k, prm[k])
        # adpcm/resample state too
        for a in range(st, st+0x60): wb(a, random.randrange(256))
    c(3<<24|(init<<16), st+0x80)  # envmixer
# reverb-ish: mix aux into main, pole filter, dmem move
c(12<<24|0|0x4000, (AL<<16)|ML)
c(12<<24|0|0x4000, (AR<<16)|MR)
c(8<<24|ML, (TMP2<<16)|N)
c(14<<24|(1<<16)|0x2000, states+0x1000)
c(10<<24|ML, (DEC_OUT<<16)|N)
# interleave and save
c(8<<24|0, (0<<16)|N)
c(13<<24, (ML<<16)|MR)
c(8<<24|0, (0<<16)|N*2)
c(6<<24, outbuf)
for i,(a,b) in enumerate(cmds): ww(LIST+i*8,a); ww(LIST+i*8+4,b)
task=[2,0,0,0, 0x04001080&0xffffff, 0xEC0, UDATA, 0x800, 0,0,0,0, LIST, len(cmds)*8, 0,0]
with open(out,'wb') as f:
    f.write(struct.pack('<16I',*task)); f.write(rd)
print(len(cmds),'cmds')
