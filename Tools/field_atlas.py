"""Bake optional BC7 caches for the large RGB sign and instrument atlases.

Uses the installed Unreal toolchain only at build time. Original PNGs are
authoritative. The game rejects a missing, corrupt or stale cache. Atlas
dimensions, texel coordinates and sampler colour space are preserved.
"""
from pathlib import Path
import ctypes as ct
import struct, os, zlib
from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[1]
HEADER = struct.Struct('<4sIII')
MAGIC = b'SFB7'

class Surface(ct.Structure):
    _fields_ = [('pixels',ct.c_void_p), ('w',ct.c_int), ('h',ct.c_int), ('stride',ct.c_int)]

def compressor():
    ue = Path(os.environ.get("UE_ROOT", r"D:\Epic Games\UE_5.9"))
    path = ue / 'Engine/Binaries/ThirdParty/Intel/ISPCTexComp/Win64-Release/ispc_texcomp.dll'
    if not path.is_file():
        return None
    lib = ct.CDLL(str(path.resolve()))
    lib.GetProfile_basic.argtypes = [ct.c_void_p]
    lib.GetProfile_basic.restype = None
    lib.CompressBlocksBC7.argtypes = [ct.POINTER(Surface), ct.c_void_p, ct.c_void_p]
    lib.CompressBlocksBC7.restype = None
    return lib

def bake(lib, path):
    with Image.open(path) as im:
        assert im.mode == 'RGB', path
        width, height = im.size
        assert 0 < width <= 8192 and 0 < height <= 8192 and not (width%4 or height%4)
        header = HEADER.pack(MAGIC,width,height,zlib.crc32(path.read_bytes()))
        dest = path.with_suffix('.sfbc')
        if dest.is_file():
            cached = dest.read_bytes()
            if cached[:HEADER.size] == header:
                try:
                    if len(zlib.decompress(cached[HEADER.size:])) == width*height:
                        return
                except zlib.error:
                    pass
        # The profile and storage are owned exclusively by the encoder.
        opts = (ct.c_uint32 * 32)()
        lib.GetProfile_basic(opts)
        block = (ct.c_uint8 * (width*height))()
        # Slice on block boundaries to avoid allocating a 64MB staging copy.
        for y in range(0,height,128):
            h=min(height-y,128)
            raw=im.crop((0,y,width,y+h)).convert('RGBA').tobytes()
            src=Surface(ct.cast(ct.c_char_p(raw),ct.c_void_p),width,h,4*width)
            lib.CompressBlocksBC7(ct.byref(src),ct.byref(block,y*width),opts)
        # Decode separately and check RGB error, including small markings.
        out=Image.frombytes('RGBA',im.size,bytes(block),'bcn',7).convert('RGB')
        rms=max(ImageStat.Stat(ImageChops.difference(im,out)).rms)
        if rms>5.0:
            raise ValueError(f'{path.name} BC7 RGB RMS {rms:.2f}')
        payload=zlib.compress(block,4)
        assert zlib.decompress(payload)==bytes(block)
        tmp=dest.with_suffix('.sfbc.new')
        tmp.write_bytes(header+payload)
        tmp.replace(dest)
        print(f'{path.name} {width}x{height} RGB RMS {rms:.2f}, VRAM {width*height*4//1048576} -> {width*height//1048576} MiB',flush=True)

def bake_atlases(folder, area):
    lib=compressor()
    if not lib:
        print('ISPCTexComp unavailable, keeping original PNGs')
        return
    for k in ('Ink','Panels','Prints','Plan','Radar'):
        file=folder/f'{area}{k}.png'
        if file.is_file():
            bake(lib,file)

if __name__=='__main__':
    for area in ('Main','Port'):
        bake_atlases(ROOT/'Content/FieldData',area)
