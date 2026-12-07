#ex2: rgb to yuv and back
# formulas and numbers used: https://en.wikipedia.org/wiki/YCbCr#JPEG_conversion


import subprocess
import numpy as np
from scipy.fft import dctn, idctn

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