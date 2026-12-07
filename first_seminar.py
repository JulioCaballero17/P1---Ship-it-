#ex2: rgb to yuv and back
# formulas and numbers used: https://en.wikipedia.org/wiki/YCbCr#JPEG_conversion


import subprocess

import numpy as np
from scipy.fft import dctn, idctn

from PIL import Image
import math
import os


class ColorTranslator:

    def rgb_to_yuv(r: int, g: int, b:int):
        y = 0.299 * r + 0.587 * g + 0.114 * b
        u = 128 - (0.168736 * r) - 0.331264 * g + 0.5 * b
        v = 128 + (0.5 * r) - 0.418688 * g - 0.081312 * b

        return y, u, v

    def yuv_to_rgb(y: float, u: float, v: float):
        r = y + 1.402 * (v - 128)
        g = y - 0.344136 * (u - 128) - 0.714136 * (v - 128)
        b = y + 1.772 * (u - 128)

        return r,g,b

    #test

    #1 red only -------------------------------------------------

    r = 255
    g = 0
    b = 0

    y, u, v = rgb_to_yuv(r,g,b)

    print(f"{r},{g},{b} -> {y},{u},{v}")

    #gives y = 76.24499999999999 // u = 84.97232 // v = 255.5

    r, g, b = yuv_to_rgb(y,u,v)

    print(f"{y},{u},{v} -> {r},{g},{b}")

    # gives r = 255.0 // g = 3.368447998752799e-05 // b = -4.8960000015085825e-05

    # --------------------------------------------------------------

    # random color

    r = 123
    g = 45
    b = 87

    y, u, v = rgb_to_yuv(r,g,b)
    
    print(f"{r},{g},{b} -> {y},{u},{v}")
    
    #gives y = 73.11 // u = 135.838592 // v = 163.58489600000001
    
    r, g, b = yuv_to_rgb(y,u,v)
    
    print(f"{y},{u},{v} -> {r},{g},{b}")

    # gives r = 123.00002419200001 // g = 45.00000301363198 // b = 86.99998502400001

    # --------------------------------------------------------------

# RGB → YUV → RGB. Do you get exactly the same values? If not, why not?

# No, we do not get exactly the same values. The reason is that both of the conversion formulas 
# introduce rounding errors. YUV do not represent all RGB colors as well, so it can introduce
# light discrepancies when converting two times.

#=================================================================================================

#ex3 - chroma "lie"

#foto 4:1:1 size -> 1.982.988 bytes
#foto 4:2:0 size -> 1.982.396 bytes
#foto 4:2:2 size -> 2.642.436 bytes
#foto 4:4:4 size -> 3.963.654 bytes

# 1. exporting in different formats: 

# ffmpeg -i (input image - foto.jpeg) -pix_fmt yuv(desired format)p -f rawvideo (output image - foto(desired format).yuv)

# 2. blur only chroma (u, v)

# ffmpeg -i (input image - foto.jpeg) -filter_complex "format=yuv444p ## (selecting format: 444p),
# extractplanes=y+u+v[y][u][v];  ##separate planes
# [u]gblur=sigma=20[ub]; ##bluring u
# [v]gblur=sigma=20[vb]; ##bluring v
# [y][ub][vb]mergeplanes=format=yuv444p:  ##merge them again
# map0s=0:map0p=0:map1s=1:map1p=0:map2s=2:map2p=0" ##remap image
# (desired output image).png)   ##output image

#3. blur only luma (y)

# ffmpeg -i (input image - foto.jpeg) -filter_complex "format=yuv444p,
# extractplanes=y+u+v[y][u][v];
# [y]gblur=sigma=20[yb];
# [yb][u][v]mergeplanes=format=yuv444p:
# map0s=0:map0p=0:map1s=1:map1p=0:map2s=2:map2p=0" blur_luma.png

#same process, only changing y


# Which one do you notice?

# only the blur in the luma.

# Explain in 2-3 lines why JPEG and every video codec do this

# To compress it: with 4:2:0, the image takes half the space. We can lose data
# because the human can't see much detail in color, only in brightness 
# (as our blur changing shows), so the quality loss is almost invisible.


#=================================================================================================

#ex: resize with ffmpeg

# to rescale using ffmpeg, we used the command in the terminal: 
# ffmpeg -i (our foto.jpeg) -vf scale=iw/(scale_desired):ih(scale_desired) (output_name.png)

#function to automate the process

    def resize(img, factor):
            scale = "scale=iw/" + str(factor) + ":ih/" + str(factor)
            output = "img_1_" + str(factor) + ".png"
            subprocess.run(["ffmpeg", "-y", "-i", img, "-vf", scale, output]) #mount the full personalized cmd prompt and run it

# Which scaling algorithm does FFmpeg use by default? 

# FFmpeg uses bicubic by default (debug shows
# flags:0x00000004 = bicubic). Neighbor takes only one pixel, so it
# looks jagged. Bicubic averages the nearby pixels, so it looks smoother.


#=================================================================================================


# Exercice 5 : ZIGZAG


def zigzag(m):
    lista = []
    for s in range(15):
        if s % 2 == 0:
            for i in range(s, -1, -1):   # going up
                j = s - i
                if i < 8 and j < 8:      # skip positions outside the matrix
                    lista.append(m[i][j])
        else:
            for i in range(0, s + 1):    # going down
                j = s - i
                if i < 8 and j < 8:
                    lista.append(m[i][j])
    return lista



def inverse_zigzag(lista):
    m = [[0]*8 for _ in range(8)]   # empty 8x8 matrix
    k = 0
    for s in range(15):
        if s % 2 == 0:
            for i in range(s, -1, -1):
                j = s - i
                if i < 8 and j < 8:
                    m[i][j] = lista[k]
                    k = k + 1
        else:
            for i in range(0, s + 1):
                j = s - i
                if i < 8 and j < 8:
                    m[i][j] = lista[k]
                    k = k + 1
    return m


#test: matrix with numbers 0 to 63 so we can see the order

m = []
for i in range(8):
    fila = []
    for j in range(8):
        fila.append(i * 8 + j)
    m.append(fila)

z = zigzag(m)
print(z)
# gives [0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, ...] (64 values)

m2 = inverse_zigzag(z)
print(m2 == m)
# gives True, we get the same matrix back


# Why this order?
# Because it goes from low to high frequencies, so after quantization all the zeros
# (high frequencies) end up together at the end of the list .


#=================================================================================================

#ex6: DCT + quantization

class DCT:

    # jpeg luminance table
    tabla = np.array([[16, 11, 10, 16, 24, 40, 51, 61],
                      [12, 12, 14, 19, 26, 58, 60, 55],
                      [14, 13, 16, 24, 40, 57, 69, 56],
                      [14, 17, 22, 29, 51, 87, 80, 62],
                      [18, 22, 37, 56, 68, 109, 103, 77],
                      [24, 35, 55, 64, 81, 104, 113, 92],
                      [49, 64, 78, 87, 103, 121, 120, 101],
                      [72, 92, 95, 98, 112, 100, 103, 99]])

    def dct(self, b):
        return dctn(b - 128, norm="ortho")   # -128 to center like jpeg

    def idct(self, f):
        return np.round(idctn(f, norm="ortho") + 128)

    # q = quality 1-100
    def quantize(self, f, q):
        if q < 50:
            escala = 5000 / q
        else:
            escala = 200 - 2*q
        t = np.floor((self.tabla * escala + 50) / 100)
        t[t < 1] = 1
        return np.round(f / t)

    def dequantize(self, f, q):
        if q < 50:
            escala = 5000 / q
        else:
            escala = 200 - 2*q
        t = np.floor((self.tabla * escala + 50) / 100)
        t[t < 1] = 1
        return f * t

#test

bloque = np.array([[52, 55, 61, 66, 70, 61, 64, 73],
                   [63, 59, 55, 90, 109, 85, 69, 72],
                   [62, 59, 68, 113, 144, 104, 66, 73],
                   [63, 58, 71, 122, 154, 106, 70, 69],
                   [67, 61, 68, 104, 126, 88, 68, 70],
                   [79, 65, 60, 70, 77, 68, 58, 75],
                   [85, 71, 64, 59, 55, 61, 65, 83],
                   [87, 79, 69, 68, 65, 76, 78, 94]])

d = DCT()
f = d.dct(bloque)
print(np.array_equal(d.idct(f), bloque))
#gives True (without quantization we get the same block)

for q in [90, 50, 10]:
    print("quality", q)
    print(d.quantize(f, q).astype(int))

#quality 90 -> the last 2 rows are 0
#quality 50 -> from row 5 everything is 0
#quality 10 -> only 6 numbers are not 0, all in the top left

# What happens to the high frequencies when the quality goes down?
# they become 0. the table gets bigger when quality is lower so the high frequencies
# (bottom right) are divided by big numbers and the round makes them 0.
# with quality 10 only the DC and a few low frequencies survive.


#=================================================================================================


#ex7: run length encoding
# we save (value, times) instead of repeating the value , useful as we applym zigzag and quantization before

def rle(lista):
    res = []
    actual = lista[0]
    cont = 1
    for i in range(1, len(lista)):
        if lista[i] == actual:
            cont = cont + 1
        else:
            res.append((actual, cont))
            actual = lista[i]
            cont = 1
    res.append((actual, cont))   # the last one is not saved inside the loop, important!!!
    return res

def inverse_rle(res):
    lista = []
    for par in res:
        for i in range(par[1]):
            lista.append(par[0])
    return lista

#test 1: simple list

l = [5, 5, 5, 2, 0, 0, 0, 0, 0, 1, 0, 0]
r = rle(l)
print(r)
#gives [(5, 3), (2, 1), (0, 5), (1, 1), (0, 2)]
print(inverse_rle(r) == l)
#gives True

#test 2: with the output of the zigzag (ex5) of the quantized block (ex6) to check if really works as we want to

for q in [90, 50, 10]:
    z = zigzag(d.quantize(f, q).astype(int).tolist())
    r = rle(z)
    print("quality", q, "->", len(r), "pairs instead of 64 values")
    print(r)
    print(inverse_rle(r) == z)

#quality 90 -> 31 pairs
#quality 50 -> 21 pairs
#quality 10 -> 13 pairs, and the last one is (0, 51) -> 51 zeros saved in 1 pair , YEEEEEAH


#=================================================================================================

#ex8: mini jpeg vs ffmpeg


# open the image in black and white
img = Image.open("foto.jpeg").convert("L")
img = np.array(img).astype(float)   # float because with uint8 the -128 breaks everything

# cut the borders so the size is multiple of 8
alto = img.shape[0] - img.shape[0] % 8
ancho = img.shape[1] - img.shape[1] % 8
img = img[:alto, :ancho]
Image.fromarray(img.astype(np.uint8)).save("original_gris.png")

d = DCT()

for q in [90, 50, 10]:
    simbolos = 0
    rec = np.zeros((alto, ancho))
    for i in range(0, alto, 8):
        for j in range(0, ancho, 8):
            bloque = img[i:i+8, j:j+8]

            # encode
            f = d.dct(bloque)
            fq = d.quantize(f, q)
            z = zigzag(fq.astype(int).tolist())
            r = rle(z)
            simbolos = simbolos + len(r)

            # decode
            z2 = inverse_rle(r)
            fq2 = np.array(inverse_zigzag(z2))
            f2 = d.dequantize(fq2, q)
            rec[i:i+8, j:j+8] = d.idct(f2)

    rec = np.clip(rec, 0, 255)   # values outside 0-255 are not valid pixels
    mse = np.mean((img - rec) ** 2)
    psnr = 10 * math.log10(255**2 / mse)
    print("mini jpeg quality", q, "->", simbolos, "rle pairs, psnr", psnr)
    Image.fromarray(rec.astype(np.uint8)).save("mini_jpeg_q" + str(q) + ".png")

#mini jpeg quality 90 -> 98970 rle pairs, psnr 58.95
#mini jpeg quality 50 -> 76594 rle pairs, psnr 46.83
#mini jpeg quality 10 -> 47986 rle pairs, psnr 36.59

# now ffmpeg with the same gray image (in ffmpeg lower q = better quality)

for n in [2, 10, 31]:
    salida = "ffmpeg_q" + str(n) + ".jpg"
    subprocess.run(["ffmpeg", "-y", "-i", "original_gris.png", "-q:v", str(n), salida])
    ff = np.array(Image.open(salida).convert("L")).astype(float)
    mse = np.mean((img - ff) ** 2)
    psnr = 10 * math.log10(255**2 / mse)
    print("ffmpeg q:v", n, "->", os.path.getsize(salida), "bytes, psnr", psnr)

#ffmpeg q:v 2 -> 62424 bytes, psnr 53.23
#ffmpeg q:v 10 -> 35464 bytes, psnr 44.92
#ffmpeg q:v 31 -> 27884 bytes, psnr 39.43

# hardest compression b/w with ffmpeg (in the terminal):
# ffmpeg -i foto.jpeg -vf format=gray -qmin 69 -qmax 69 -q:v 69 bw_hard.jpg
# normally q:v goes up to 31, with qmin/qmax we can force it up to 69
# -> 26361 bytes (the original foto.jpeg is 67656), with q:v 31 it was 27884

# Comments:
# our mini jpeg works, the more we lower the quality the less rle pairs and the lower psnr.
# but it loses against ffmpeg: with quality 10 we have 47986 pairs (each pair is at least
# 2 numbers so ~96000 bytes) and psnr 36.6, and ffmpeg with q:v 31 has 27884 bytes and psnr 39.4.
# ffmpeg also does huffman, optimized tables and real bytes, we only count rle pairs.
# the psnr with high quality is very high (58) because foto.jpeg was already a jpeg, so the
# 8x8 blocks were already quantized before.
# in the hardest b/w compression you can see the 8x8 squares (blocking) and small details
# disappear, but going from q:v 31 to 69 the file only goes down ~1.5 KB because almost
# only the DC of each block is left and that can't be compressed more.

#=================================================================================================
#=================================================================================================

#ex9 - DWT, jpeg vs jpeg2000

import pywt

class DWT:

    def __init__(self, wavelet="haar"):
        self.wavelet = wavelet   # haar is the simplest one

    def encode(self, img):
        LL, (LH, HL, HH) = pywt.dwt2(img.astype(float), self.wavelet)
        return LL, LH, HL, HH

    def decode(self, LL, LH, HL, HH):
        return pywt.idwt2((LL, (LH, HL, HH)), self.wavelet)

    def show_subbands(self, LL, LH, HL, HH, salida):
  
        def normalizar(x):
            x = np.abs(x)
            return (x / x.max() * 255).astype(np.uint8)

        ll = (LL / LL.max() * 255).astype(np.uint8)
        arriba = np.hstack([ll, normalizar(LH)])
        abajo = np.hstack([normalizar(HL), normalizar(HH)])
        Image.fromarray(np.vstack([arriba, abajo])).save(salida)


w = DWT()
LL, LH, HL, HH = w.encode(img)
print(img.shape, "->", LL.shape)
w.show_subbands(LL, LH, HL, HH, "dwt_subbands.png")

rec = w.decode(LL, LH, HL, HH)[:img.shape[0], :img.shape[1]]
print("max error:", np.max(np.abs(rec - img)))

# gives (1161, 1138) -> (581, 569): each subband is half the size
# (1161 is odd, so pywt rounds up to 581)
# max error: 1.7e-13 -> the reconstruction is perfect, that tiny error is
# just floating point precision. the DWT alone loses nothing, the loss in
# jpeg2000 comes from quantizing the subbands (like the DCT in jpeg)
