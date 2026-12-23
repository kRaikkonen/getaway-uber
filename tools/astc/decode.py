# Decodes ASTC 4x4 blocks with Mesa's own software decoder (no code of ours) and compares with the original: python3 decode.py folder   (in WSL)
import ctypes as C, sys, glob, os, math
os.environ.update(LIBGL_ALWAYS_SOFTWARE='1', GALLIUM_DRIVER='llvmpipe', EGL_PLATFORM='surfaceless')
E = C.CDLL('libEGL.so.1'); E.eglGetProcAddress.restype = C.c_void_p; E.eglGetPlatformDisplay.restype = C.c_void_p; E.eglCreateContext.restype = C.c_void_p
P = C.c_void_p; I = C.c_int
d = E.eglGetPlatformDisplay(0x31DD, None, None); a, b = I(), I(); assert E.eglInitialize(P(d), C.byref(a), C.byref(b)); assert E.eglBindAPI(0x30A0)
cfg, n = P(), I(); E.eglChooseConfig(P(d), (I * 5)(0x3040, 0x40, 0x3033, 0, 0x3038), C.byref(cfg), 1, C.byref(n)); ctx = E.eglCreateContext(P(d), cfg, None, (I * 3)(0x3098, 3, 0x3038)); assert ctx, hex(E.eglGetError()); assert E.eglMakeCurrent(P(d), None, None, P(ctx))
def gl(name, res, *args): f = C.CFUNCTYPE(res, *args)(E.eglGetProcAddress(name.encode())); return f
U = C.c_uint; S = C.c_char_p
getstr = gl('glGetString', S, U); print(getstr(0x1F01).decode(), getstr(0x1F02).decode(), 'astc' , b'astc_ldr' in getstr(0x1F03))
gen = gl('glGenTextures', None, I, C.POINTER(U)); bind = gl('glBindTexture', None, U, U); par = gl('glTexParameteri', None, U, U, I); comp = gl('glCompressedTexImage2D', None, U, I, U, I, I, I, I, P); err = gl('glGetError', U); fbog = gl('glGenFramebuffers', None, I, C.POINTER(U)); fbob = gl('glBindFramebuffer', None, U, U); att = gl('glFramebufferTexture2D', None, U, U, U, U, I); img = gl('glTexImage2D', None, U, I, I, I, I, I, U, U, P); vp = gl('glViewport', None, I, I, I, I); draw = gl('glDrawArrays', None, U, I, I); rd = gl('glReadPixels', None, I, I, I, I, U, U, P)
mk = gl('glCreateShader', U, U); src = gl('glShaderSource', None, U, I, C.POINTER(S), P); cs = gl('glCompileShader', None, U); pg = gl('glCreateProgram', U); at = gl('glAttachShader', None, U, U); ln = gl('glLinkProgram', None, U); use = gl('glUseProgram', None, U); store = gl('glPixelStorei', None, U, I)
p = pg()
for k, t in ((0x8B31, b'#version 300 es\nvoid main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);gl_Position=vec4(p,0,1);}'), (0x8B30, b'#version 300 es\nprecision highp float;uniform sampler2D t;out vec4 o;void main(){o=texelFetch(t,ivec2(gl_FragCoord.xy),0);}')):
    s = mk(k); src(s, 1, (S * 1)(t), None); cs(s); at(p, s)
ln(p); use(p); store(0x0D05, 1)
def tex(): x = U(); gen(1, C.byref(x)); bind(0x0DE1, x.value); [par(0x0DE1, q, 0x2600) for q in (0x2801, 0x2800)]; return x.value
import numpy as np
for f in sorted(glob.glob(sys.argv[1] + '/*.astc')):
    name, w, h = os.path.basename(f)[:-5].rsplit('_', 2); w, h = int(w), int(h); D = np.fromfile(f, np.uint8); A = np.fromfile(f[:-5] + '.rgba', np.uint8).reshape(h, w, 4).astype(int)
    o = tex(); img(0x0DE1, 0, 0x8058, w, h, 0, 0x1908, 0x1401, None); q = U(); fbog(1, C.byref(q)); fbob(0x8D40, q.value); att(0x8D40, 0x8CE0, 0x0DE1, o, 0); t = tex(); comp(0x0DE1, 0, 0x93B0, w, h, 0, D.size, D.ctypes.data_as(P)); e = err(); vp(0, 0, w, h); draw(4, 0, 3); B = np.zeros((h, w, 4), np.uint8); rd(0, 0, w, h, 0x1908, 0x1401, B.ctypes.data_as(P))
    x = (A - B.astype(int)); mse = (x.astype(float) ** 2).mean((0, 1)); print(f'{name:18s} {w}x{h} err {e} dB', ' '.join('%5.1f' % (10 * math.log10(65025 / (m + 1e-9))) for m in mse), ' over 24: %.2f %%' % (100 * (abs(x[..., :3]) > 24).mean())); B.tofile(f[:-5] + '.dec')
