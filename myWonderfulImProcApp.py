import sys
import math
import colorsys
import time
from array import array
from collections import deque
from PIL import Image

######################
# FUNCTION DEFINITIONS
######################

def doBrightness(pixels, param):
    value = float(param)
    result = []
    for pixel in pixels:
        if isinstance(pixel, tuple):
            new_pixel = tuple(max(0, min(255, int(channel + value))) for channel in pixel)
        else:
            new_pixel = max(0, min(255, int(pixel + value)))
        result.append(new_pixel)
    return result

def doContrast(pixels, param):
    factor = float(param)
    result = []
    if factor < 0:
        raise ValueError("Contrast factor cannot be negative !")
    for pixel in pixels:
        if isinstance(pixel, tuple):
            new_pixel = tuple(max(0, min(255, int((channel - 128) * factor + 128))) for channel in pixel)
        else:
            new_pixel = max(0, min(255, int((pixel - 128) * factor + 128)))
        result.append(new_pixel)
    return result

def doNegative(pixels):
    result = []
    for pixel in pixels:
        if isinstance(pixel, tuple):
            new_pixel = tuple(255 - channel for channel in pixel)
        else:
            new_pixel = 255 - pixel
        result.append(new_pixel)
    return result

def doHflip(pixels, width, height):
    result = []
    for y in range(height):
        row_end_index = (y * width) + width - 1
        for x in range(width):
            pixel = pixels[row_end_index - x]
            result.append(pixel)
    return result

def doVflip(pixels, width, height):
    result = []
    for y in range(height):
        bottom_y = (height - 1) - y
        row_start_index = bottom_y * width
        for x in range(width):
            pixel = pixels[row_start_index + x]
            result.append(pixel)
    return result

def doDflip(pixels, width, height):
    result = []
    for y in range(height):
        bottom_y = (height - 1) - y
        for x in range(width):
            right_x = (width - 1) - x
            old_index = (bottom_y * width) + right_x
            result.append(pixels[old_index])
    return result

def doShrink(pixels, width, height, param):
    factor = int(param)
    if factor <= 0:
        raise ValueError("Shrink factor must be greater than 0!")
        
    result = []
    new_width = width // factor
    new_height = height // factor
    is_rgb = isinstance(pixels[0], tuple)
    
    for y in range(new_height):
        for x in range(new_width):
            if is_rgb:
                sum_r, sum_g, sum_b = 0, 0, 0
                count = 0
                for dy in range(factor):
                    for dx in range(factor):
                        old_y = (y * factor) + dy
                        old_x = (x * factor) + dx
                        pixel = pixels[old_y * width + old_x]
                        sum_r += pixel[0]
                        sum_g += pixel[1]
                        sum_b += pixel[2]
                        count += 1
                result.append((int(sum_r/count), int(sum_g/count), int(sum_b/count)))
            else:
                sum_v = 0
                count = 0
                for dy in range(factor):
                    for dx in range(factor):
                        old_y = (y * factor) + dy
                        old_x = (x * factor) + dx
                        sum_v += pixels[old_y * width + old_x]
                        count += 1
                result.append(int(sum_v/count))
                
    return result, new_width, new_height

def doEnlarge(pixels, width, height, param):
    factor = int(param)
    if factor <= 0:
        raise ValueError("Enlarge factor must be greater than 0!")
        
    result = []
    new_width = width * factor
    new_height = height * factor
    is_rgb = isinstance(pixels[0], tuple)
    
    for y in range(new_height):
        for x in range(new_width):
            old_x = x / factor
            old_y = y / factor
            
            x1 = int(old_x)
            y1 = int(old_y)
            x2 = min(x1 + 1, width - 1)
            y2 = min(y1 + 1, height - 1)
            
            dx = old_x - x1
            dy = old_y - y1
            
            p11 = pixels[y1 * width + x1]
            p21 = pixels[y1 * width + x2]
            p12 = pixels[y2 * width + x1]
            p22 = pixels[y2 * width + x2]
            
            if is_rgb:
                new_pixel = []
                for c in range(3):
                    top = p11[c] * (1 - dx) + p21[c] * dx
                    bottom = p12[c] * (1 - dx) + p22[c] * dx
                    val = top * (1 - dy) + bottom * dy
                    new_pixel.append(int(val))
                result.append(tuple(new_pixel))
            else:
                top = p11 * (1 - dx) + p21 * dx
                bottom = p12 * (1 - dx) + p22 * dx
                val = top * (1 - dy) + bottom * dy
                result.append(int(val))
                
    return result, new_width, new_height

def doMin(pixels, width, height, param):
    window_size = int(param)
    if window_size % 2 == 0 or window_size < 3:
        raise ValueError("Window size must be an odd integer >= 3")
        
    result = []
    is_rgb = isinstance(pixels[0], tuple)
    offset = window_size // 2
    
    for y in range(height):
        for x in range(width):
            window = []
            for wy in range(y - offset, y + offset + 1):
                cy = max(0, min(height - 1, wy))
                for wx in range(x - offset, x + offset + 1):
                    cx = max(0, min(width - 1, wx))
                    window.append(pixels[cy * width + cx])
            
            if is_rgb:
                r_min = min(p[0] for p in window)
                g_min = min(p[1] for p in window)
                b_min = min(p[2] for p in window)
                result.append((r_min, g_min, b_min))
            else:
                result.append(min(window))
                
    return result

def doMax(pixels, width, height, param):
    window_size = int(param)
    if window_size % 2 == 0 or window_size < 3:
        raise ValueError("Window size must be an odd integer >= 3")
        
    result = []
    is_rgb = isinstance(pixels[0], tuple)
    offset = window_size // 2
    
    for y in range(height):
        for x in range(width):
            window = []
            for wy in range(y - offset, y + offset + 1):
                cy = max(0, min(height - 1, wy))
                for wx in range(x - offset, x + offset + 1):
                    cx = max(0, min(width - 1, wx))
                    window.append(pixels[cy * width + cx])
            
            if is_rgb:
                r_max = max(p[0] for p in window)
                g_max = max(p[1] for p in window)
                b_max = max(p[2] for p in window)
                result.append((r_max, g_max, b_max))
            else:
                result.append(max(window))
                
    return result

def doAdaptive(pixels, width, height, param):
    s_max = int(param)
    if s_max % 2 == 0 or s_max < 3:
        raise ValueError("Maximum window size (Smax) must be an odd integer >= 3")
        
    result = []
    is_rgb = isinstance(pixels[0], tuple)
    
    def adaptive_process(x, y, channel_idx=None):
        window_size = 3
        
        while window_size <= s_max:
            offset = window_size // 2
            window = []
            
            for wy in range(y - offset, y + offset + 1):
                cy = max(0, min(height - 1, wy))
                for wx in range(x - offset, x + offset + 1):
                    cx = max(0, min(width - 1, wx))
                    val = pixels[cy * width + cx]
                    
                    if channel_idx is not None:
                        window.append(val[channel_idx])
                    else:
                        window.append(val)
            
            z_min = min(window)
            z_max = max(window)
            sorted_window = sorted(window)
            z_med = sorted_window[len(sorted_window) // 2]
            
            pixel_val = pixels[y * width + x]
            z_xy = pixel_val[channel_idx] if channel_idx is not None else pixel_val
            
            A1 = z_med - z_min
            A2 = z_med - z_max
            
            if A1 > 0 and A2 < 0:
                B1 = z_xy - z_min
                B2 = z_xy - z_max
                if B1 > 0 and B2 < 0:
                    return z_xy
                else:
                    return z_med
            else:
                window_size += 2
                
        pixel_val = pixels[y * width + x]
        return pixel_val[channel_idx] if channel_idx is not None else pixel_val

    for y in range(height):
        for x in range(width):
            if is_rgb:
                new_pixel = (
                    adaptive_process(x, y, 0),
                    adaptive_process(x, y, 1),
                    adaptive_process(x, y, 2)
                )
                result.append(new_pixel)
            else:
                result.append(adaptive_process(x, y, None))
                
    return result

def doMSE(pixels1, pixels2):
    if len(pixels1) != len(pixels2):
        raise ValueError("Images must have the exact same dimensions for comparison.")
        
    MN = len(pixels1)
    
    if isinstance(pixels1[0], tuple):
        mse_r = sum((p1[0] - p2[0]) ** 2 for p1, p2 in zip(pixels1, pixels2)) / MN
        mse_g = sum((p1[1] - p2[1]) ** 2 for p1, p2 in zip(pixels1, pixels2)) / MN
        mse_b = sum((p1[2] - p2[2]) ** 2 for p1, p2 in zip(pixels1, pixels2)) / MN
        return (mse_r, mse_g, mse_b)
    else:
        mse = sum((v1 - v2) ** 2 for v1, v2 in zip(pixels1, pixels2)) / MN
        return mse

def doPMSE(pixels1, pixels2):
    if len(pixels1) != len(pixels2):
        raise ValueError("Images must have the exact same dimensions for comparison.")
        
    MN = len(pixels1)
    
    if isinstance(pixels1[0], tuple):
        sse_r = sum((p1[0] - p2[0]) ** 2 for p1, p2 in zip(pixels1, pixels2))
        sse_g = sum((p1[1] - p2[1]) ** 2 for p1, p2 in zip(pixels1, pixels2))
        sse_b = sum((p1[2] - p2[2]) ** 2 for p1, p2 in zip(pixels1, pixels2))
        
        max_r = max(p[0] for p in pixels1)
        max_g = max(p[1] for p in pixels1)
        max_b = max(p[2] for p in pixels1)
        
        pmse_r = (sse_r / MN) / (max_r ** 2) if max_r != 0 else float('inf')
        pmse_g = (sse_g / MN) / (max_g ** 2) if max_g != 0 else float('inf')
        pmse_b = (sse_b / MN) / (max_b ** 2) if max_b != 0 else float('inf')
        
        return (pmse_r, pmse_g, pmse_b)
    else:
        sse = sum((v1 - v2) ** 2 for v1, v2 in zip(pixels1, pixels2))
        max_f = max(pixels1)
        if max_f == 0:
            return float('inf')
        return (sse / MN) / (max_f ** 2)

def doSNR(pixels1, pixels2):
    if len(pixels1) != len(pixels2):
        raise ValueError("Images must have the exact same dimensions for comparison.")
        
    if isinstance(pixels1[0], tuple):
        sse_r = sum((p1[0] - p2[0]) ** 2 for p1, p2 in zip(pixels1, pixels2))
        sse_g = sum((p1[1] - p2[1]) ** 2 for p1, p2 in zip(pixels1, pixels2))
        sse_b = sum((p1[2] - p2[2]) ** 2 for p1, p2 in zip(pixels1, pixels2))
        
        sum_sq_r = sum(p[0] ** 2 for p in pixels1)
        sum_sq_g = sum(p[1] ** 2 for p in pixels1)
        sum_sq_b = sum(p[2] ** 2 for p in pixels1)
        
        snr_r = 10 * math.log10(sum_sq_r / sse_r) if sse_r != 0 else float('inf')
        snr_g = 10 * math.log10(sum_sq_g / sse_g) if sse_g != 0 else float('inf')
        snr_b = 10 * math.log10(sum_sq_b / sse_b) if sse_b != 0 else float('inf')
        
        return (snr_r, snr_g, snr_b)
    else:
        sse = sum((v1 - v2) ** 2 for v1, v2 in zip(pixels1, pixels2))
        if sse == 0:
            return float('inf')
        sum_sq = sum(v ** 2 for v in pixels1)
        return 10 * math.log10(sum_sq / sse)

def doPSNR(pixels1, pixels2):
    if len(pixels1) != len(pixels2):
        raise ValueError("Images must have the exact same dimensions for comparison.")
        
    MN = len(pixels1)
    
    if isinstance(pixels1[0], tuple):
        sse_r = sum((p1[0] - p2[0]) ** 2 for p1, p2 in zip(pixels1, pixels2))
        sse_g = sum((p1[1] - p2[1]) ** 2 for p1, p2 in zip(pixels1, pixels2))
        sse_b = sum((p1[2] - p2[2]) ** 2 for p1, p2 in zip(pixels1, pixels2))
        
        max_r = max(p[0] for p in pixels1)
        max_g = max(p[1] for p in pixels1)
        max_b = max(p[2] for p in pixels1)
        
        psnr_r = 10 * math.log10((MN * (max_r ** 2)) / sse_r) if sse_r != 0 else float('inf')
        psnr_g = 10 * math.log10((MN * (max_g ** 2)) / sse_g) if sse_g != 0 else float('inf')
        psnr_b = 10 * math.log10((MN * (max_b ** 2)) / sse_b) if sse_b != 0 else float('inf')
        
        return (psnr_r, psnr_g, psnr_b)
    else:
        sse = sum((v1 - v2) ** 2 for v1, v2 in zip(pixels1, pixels2))
        if sse == 0:
            return float('inf')
        max_f = max(pixels1)
        return 10 * math.log10((MN * (max_f ** 2)) / sse)

def doMD(pixels1, pixels2):
    if len(pixels1) != len(pixels2):
        raise ValueError("Images must have the exact same dimensions for comparison.")

    if isinstance(pixels1[0], tuple):
        md_r = max(abs(p1[0] - p2[0]) for p1, p2 in zip(pixels1, pixels2))
        md_g = max(abs(p1[1] - p2[1]) for p1, p2 in zip(pixels1, pixels2))
        md_b = max(abs(p1[2] - p2[2]) for p1, p2 in zip(pixels1, pixels2))
        return (md_r, md_g, md_b)
    else:
        return max(abs(v1 - v2) for v1, v2 in zip(pixels1, pixels2))

def doHistogram(pixels):
    hist_w = 256
    hist_h = 200
    is_rgb = isinstance(pixels[0], tuple)

    if is_rgb:
        result = [(255, 255, 255)] * (hist_w * hist_h)
        hist_r, hist_g, hist_b = [0] * 256, [0] * 256, [0] * 256

        for p in pixels:
            hist_r[p[0]] += 1
            hist_g[p[1]] += 1
            hist_b[p[2]] += 1

        max_val = max(max(hist_r), max(hist_g), max(hist_b))
        if max_val == 0: max_val = 1

        for x in range(256):
            r_bar = int((hist_r[x] / max_val) * hist_h)
            g_bar = int((hist_g[x] / max_val) * hist_h)
            b_bar = int((hist_b[x] / max_val) * hist_h)

            for y in range(hist_h):
                r_col = 255 if (hist_h - y) > r_bar else 0
                g_col = 255 if (hist_h - y) > g_bar else 0
                b_col = 255 if (hist_h - y) > b_bar else 0
                result[y * hist_w + x] = (r_col, g_col, b_col)
    else:
        result = [255] * (hist_w * hist_h)
        hist = [0] * 256

        for p in pixels:
            hist[p] += 1

        max_val = max(hist)
        if max_val == 0: max_val = 1

        for x in range(256):
            bar_h = int((hist[x] / max_val) * hist_h)
            for y in range(hist_h - bar_h, hist_h):
                result[y * hist_w + x] = 0

    return result, hist_w, hist_h

def doHexponent(pixels, g_min_param, g_max_param):
    g_min = int(g_min_param)
    g_max = int(g_max_param)
    if not (0 <= g_min < g_max <= 255):
        raise ValueError("g_min and g_max must satisfy 0 <= g_min < g_max <= 255.")

    N = len(pixels)
    if N <= 1:
        raise ValueError("Image must contain at least 2 pixels.")

    alpha = math.log(N) / (g_max - g_min)
    is_rgb = isinstance(pixels[0], tuple)
    result = []

    def calculate_lut(hist):
        cdf = [0] * 256
        cdf[0] = hist[0]
        for i in range(1, 256):
            cdf[i] = cdf[i - 1] + hist[i]

        lut = [0] * 256
        for i in range(256):
            cdf_val = cdf[i]
            if cdf_val >= N:
                cdf_val = N - 1
            val = g_min - (1.0 / alpha) * math.log(1.0 - (cdf_val / float(N)))
            lut[i] = max(g_min, min(g_max, int(round(val))))
        return lut

    if is_rgb:
        hsv_pixels = []
        hist_v = [0] * 256
        for r, g, b in pixels:
            h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            v_int = int(round(v * 255))
            hsv_pixels.append((h, s, v_int))
            hist_v[v_int] += 1

        lut_v = calculate_lut(hist_v)

        for h, s, v_int in hsv_pixels:
            new_v = lut_v[v_int] / 255.0
            r, g, b = colorsys.hsv_to_rgb(h, s, new_v)
            result.append((
                max(0, min(255, int(round(r * 255)))),
                max(0, min(255, int(round(g * 255)))),
                max(0, min(255, int(round(b * 255))))
            ))
    else:
        hist = [0] * 256
        for p in pixels:
            hist[p] += 1

        lut = calculate_lut(hist)
        for p in pixels:
            result.append(lut[p])

    return result

def doCMean(pixels):
    N = len(pixels)
    is_rgb = isinstance(pixels[0], tuple)
    if is_rgb:
        hr, hg, hb = [0] * 256, [0] * 256, [0] * 256
        for p in pixels:
            hr[p[0]] += 1
            hg[p[1]] += 1
            hb[p[2]] += 1
        mean_r = sum(m * hr[m] for m in range(256)) / N
        mean_g = sum(m * hg[m] for m in range(256)) / N
        mean_b = sum(m * hb[m] for m in range(256)) / N
        return (mean_r, mean_g, mean_b)
    else:
        h = [0] * 256
        for p in pixels:
            h[p] += 1
        return sum(m * h[m] for m in range(256)) / N

def doCVariance(pixels):
    N = len(pixels)
    is_rgb = isinstance(pixels[0], tuple)
    if is_rgb:
        hr, hg, hb = [0] * 256, [0] * 256, [0] * 256
        for p in pixels:
            hr[p[0]] += 1
            hg[p[1]] += 1
            hb[p[2]] += 1
        mean_r = sum(m * hr[m] for m in range(256)) / N
        mean_g = sum(m * hg[m] for m in range(256)) / N
        mean_b = sum(m * hb[m] for m in range(256)) / N
        var_r = sum(((m - mean_r) ** 2) * hr[m] for m in range(256)) / N
        var_g = sum(((m - mean_g) ** 2) * hg[m] for m in range(256)) / N
        var_b = sum(((m - mean_b) ** 2) * hb[m] for m in range(256)) / N
        return (var_r, var_g, var_b)
    else:
        h = [0] * 256
        for p in pixels:
            h[p] += 1
        mean = sum(m * h[m] for m in range(256)) / N
        return sum(((m - mean) ** 2) * h[m] for m in range(256)) / N

def doCStdev(pixels):
    N = len(pixels)
    is_rgb = isinstance(pixels[0], tuple)
    if is_rgb:
        hr, hg, hb = [0] * 256, [0] * 256, [0] * 256
        for p in pixels:
            hr[p[0]] += 1
            hg[p[1]] += 1
            hb[p[2]] += 1
        mean_r = sum(m * hr[m] for m in range(256)) / N
        mean_g = sum(m * hg[m] for m in range(256)) / N
        mean_b = sum(m * hb[m] for m in range(256)) / N
        var_r = sum(((m - mean_r) ** 2) * hr[m] for m in range(256)) / N
        var_g = sum(((m - mean_g) ** 2) * hg[m] for m in range(256)) / N
        var_b = sum(((m - mean_b) ** 2) * hb[m] for m in range(256)) / N
        return (math.sqrt(var_r), math.sqrt(var_g), math.sqrt(var_b))
    else:
        h = [0] * 256
        for p in pixels:
            h[p] += 1
        mean = sum(m * h[m] for m in range(256)) / N
        var = sum(((m - mean) ** 2) * h[m] for m in range(256)) / N
        return math.sqrt(var)

def doCVarCoI(pixels):
    N = len(pixels)
    is_rgb = isinstance(pixels[0], tuple)
    if is_rgb:
        hr, hg, hb = [0] * 256, [0] * 256, [0] * 256
        for p in pixels:
            hr[p[0]] += 1
            hg[p[1]] += 1
            hb[p[2]] += 1
        mean_r = sum(m * hr[m] for m in range(256)) / N
        mean_g = sum(m * hg[m] for m in range(256)) / N
        mean_b = sum(m * hb[m] for m in range(256)) / N
        var_r = sum(((m - mean_r) ** 2) * hr[m] for m in range(256)) / N
        var_g = sum(((m - mean_g) ** 2) * hg[m] for m in range(256)) / N
        var_b = sum(((m - mean_b) ** 2) * hb[m] for m in range(256)) / N
        vc_r = math.sqrt(var_r) / mean_r if mean_r != 0 else float('inf')
        vc_g = math.sqrt(var_g) / mean_g if mean_g != 0 else float('inf')
        vc_b = math.sqrt(var_b) / mean_b if mean_b != 0 else float('inf')
        return (vc_r, vc_g, vc_b)
    else:
        h = [0] * 256
        for p in pixels:
            h[p] += 1
        mean = sum(m * h[m] for m in range(256)) / N
        var = sum(((m - mean) ** 2) * h[m] for m in range(256)) / N
        return math.sqrt(var) / mean if mean != 0 else float('inf')

def doCAsyCo(pixels):
    N = len(pixels)
    is_rgb = isinstance(pixels[0], tuple)
    if is_rgb:
        hr, hg, hb = [0] * 256, [0] * 256, [0] * 256
        for p in pixels:
            hr[p[0]] += 1
            hg[p[1]] += 1
            hb[p[2]] += 1
        mean_r = sum(m * hr[m] for m in range(256)) / N
        mean_g = sum(m * hg[m] for m in range(256)) / N
        mean_b = sum(m * hb[m] for m in range(256)) / N
        var_r = sum(((m - mean_r) ** 2) * hr[m] for m in range(256)) / N
        var_g = sum(((m - mean_g) ** 2) * hg[m] for m in range(256)) / N
        var_b = sum(((m - mean_b) ** 2) * hb[m] for m in range(256)) / N
        std_r, std_g, std_b = math.sqrt(var_r), math.sqrt(var_g), math.sqrt(var_b)

        asy_r = (1 / (std_r ** 3)) * (sum(((m - mean_r) ** 3) * hr[m] for m in range(256)) / N) if std_r != 0 else float('inf')
        asy_g = (1 / (std_g ** 3)) * (sum(((m - mean_g) ** 3) * hg[m] for m in range(256)) / N) if std_g != 0 else float('inf')
        asy_b = (1 / (std_b ** 3)) * (sum(((m - mean_b) ** 3) * hb[m] for m in range(256)) / N) if std_b != 0 else float('inf')
        return (asy_r, asy_g, asy_b)
    else:
        h = [0] * 256
        for p in pixels:
            h[p] += 1
        mean = sum(m * h[m] for m in range(256)) / N
        var = sum(((m - mean) ** 2) * h[m] for m in range(256)) / N
        std = math.sqrt(var)
        if std == 0: return float('inf')
        return (1 / (std ** 3)) * (sum(((m - mean) ** 3) * h[m] for m in range(256)) / N)

def doCFlaCo(pixels):
    N = len(pixels)
    is_rgb = isinstance(pixels[0], tuple)
    if is_rgb:
        hr, hg, hb = [0] * 256, [0] * 256, [0] * 256
        for p in pixels:
            hr[p[0]] += 1
            hg[p[1]] += 1
            hb[p[2]] += 1
        mean_r = sum(m * hr[m] for m in range(256)) / N
        mean_g = sum(m * hg[m] for m in range(256)) / N
        mean_b = sum(m * hb[m] for m in range(256)) / N
        var_r = sum(((m - mean_r) ** 2) * hr[m] for m in range(256)) / N
        var_g = sum(((m - mean_g) ** 2) * hg[m] for m in range(256)) / N
        var_b = sum(((m - mean_b) ** 2) * hb[m] for m in range(256)) / N
        std_r, std_g, std_b = math.sqrt(var_r), math.sqrt(var_g), math.sqrt(var_b)

        fla_r = (1 / (std_r ** 4)) * (sum(((m - mean_r) ** 4) * hr[m] for m in range(256)) / N) - 3 if std_r != 0 else float('inf')
        fla_g = (1 / (std_g ** 4)) * (sum(((m - mean_g) ** 4) * hg[m] for m in range(256)) / N) - 3 if std_g != 0 else float('inf')
        fla_b = (1 / (std_b ** 4)) * (sum(((m - mean_b) ** 4) * hb[m] for m in range(256)) / N) - 3 if std_b != 0 else float('inf')
        return (fla_r, fla_g, fla_b)
    else:
        h = [0] * 256
        for p in pixels:
            h[p] += 1
        mean = sum(m * h[m] for m in range(256)) / N
        var = sum(((m - mean) ** 2) * h[m] for m in range(256)) / N
        std = math.sqrt(var)
        if std == 0: return float('inf')
        return (1 / (std ** 4)) * (sum(((m - mean) ** 4) * h[m] for m in range(256)) / N) - 3

def doCVarCoII(pixels):
    N = len(pixels)
    is_rgb = isinstance(pixels[0], tuple)
    if is_rgb:
        hr, hg, hb = [0] * 256, [0] * 256, [0] * 256
        for p in pixels:
            hr[p[0]] += 1
            hg[p[1]] += 1
            hb[p[2]] += 1
        vc2_r = (1 / (N ** 2)) * sum(h ** 2 for h in hr)
        vc2_g = (1 / (N ** 2)) * sum(h ** 2 for h in hg)
        vc2_b = (1 / (N ** 2)) * sum(h ** 2 for h in hb)
        return (vc2_r, vc2_g, vc2_b)
    else:
        h = [0] * 256
        for p in pixels:
            h[p] += 1
        return (1 / (N ** 2)) * sum(val ** 2 for val in h)

def doCEntropy(pixels):
    N = len(pixels)
    is_rgb = isinstance(pixels[0], tuple)
    if is_rgb:
        hr, hg, hb = [0] * 256, [0] * 256, [0] * 256
        for p in pixels:
            hr[p[0]] += 1
            hg[p[1]] += 1
            hb[p[2]] += 1

        ent_r, ent_g, ent_b = 0, 0, 0
        for val in hr:
            if val > 0: ent_r -= (val / N) * math.log2(val / N)
        for val in hg:
            if val > 0: ent_g -= (val / N) * math.log2(val / N)
        for val in hb:
            if val > 0: ent_b -= (val / N) * math.log2(val / N)
        return (ent_r, ent_g, ent_b)
    else:
        h = [0] * 256
        for p in pixels:
            h[p] += 1
        entropy = 0
        for val in h:
            if val > 0:
                p = val / N
                entropy -= p * math.log2(p)
        return entropy

def doConvolutionUniversal(pixels, width, height, mask):
    result = []
    is_rgb = isinstance(pixels[0], tuple)

    for y in range(height):
        for x in range(width):
            if is_rgb:
                sum_r, sum_g, sum_b = 0, 0, 0
                for dy in range(-1, 2):
                    for dx in range(-1, 2):
                        cy = max(0, min(height - 1, y + dy))
                        cx = max(0, min(width - 1, x + dx))
                        weight = mask[dy + 1][dx + 1]

                        p = pixels[cy * width + cx]
                        sum_r += p[0] * weight
                        sum_g += p[1] * weight
                        sum_b += p[2] * weight
                result.append((
                    min(255, abs(int(sum_r))),
                    min(255, abs(int(sum_g))),
                    min(255, abs(int(sum_b)))
                ))
            else:
                sum_v = 0
                for dy in range(-1, 2):
                    for dx in range(-1, 2):
                        cy = max(0, min(height - 1, y + dy))
                        cx = max(0, min(width - 1, x + dx))
                        weight = mask[dy + 1][dx + 1]

                        sum_v += pixels[cy * width + cx] * weight
                result.append(min(255, abs(int(sum_v))))
    return result

def doLaplaceOptimized(pixels, width, height):
    result = []
    is_rgb = isinstance(pixels[0], tuple)

    if is_rgb:
        col_r = [0] * width
        col_g = [0] * width
        col_b = [0] * width

        for y in range(height):
            y_up = max(0, y - 1) * width
            y_cen = y * width
            y_down = min(height - 1, y + 1) * width

            for x in range(width):
                p_u = pixels[y_up + x]
                p_c = pixels[y_cen + x]
                p_d = pixels[y_down + x]
                col_r[x] = p_u[0] + p_c[0] + p_d[0]
                col_g[x] = p_u[1] + p_c[1] + p_d[1]
                col_b[x] = p_u[2] + p_c[2] + p_d[2]

            x1 = min(width - 1, 1)
            box_r = col_r[0] + col_r[0] + col_r[x1]
            box_g = col_g[0] + col_g[0] + col_g[x1]
            box_b = col_b[0] + col_b[0] + col_b[x1]

            for x in range(width):
                c = pixels[y_cen + x]
                r_val = abs(box_r - ((c[0] << 3) + c[0]))
                g_val = abs(box_g - ((c[1] << 3) + c[1]))
                b_val = abs(box_b - ((c[2] << 3) + c[2]))

                result.append((min(255, r_val), min(255, g_val), min(255, b_val)))

                x_out = max(0, x - 1)
                x_in = min(width - 1, x + 2)
                box_r += col_r[x_in] - col_r[x_out]
                box_g += col_g[x_in] - col_g[x_out]
                box_b += col_b[x_in] - col_b[x_out]
    else:
        col_v = [0] * width
        for y in range(height):
            y_up = max(0, y - 1) * width
            y_cen = y * width
            y_down = min(height - 1, y + 1) * width

            for x in range(width):
                col_v[x] = pixels[y_up + x] + pixels[y_cen + x] + pixels[y_down + x]

            x1 = min(width - 1, 1)
            box_v = col_v[0] + col_v[0] + col_v[x1]

            for x in range(width):
                c = pixels[y_cen + x]
                v = abs(box_v - ((c << 3) + c))
                result.append(min(255, v))

                x_out = max(0, x - 1)
                x_in = min(width - 1, x + 2)
                box_v += col_v[x_in] - col_v[x_out]

    return result

def doRobertsII(pixels, width, height):
    result = []
    is_rgb = isinstance(pixels[0], tuple)
    
    for y in range(height):
        for x in range(width):
            x_curr = x
            y_curr = y
            x_next = min(width - 1, x + 1)
            y_next = min(height - 1, y + 1)
            
            if is_rgb:
                p00 = pixels[y_curr * width + x_curr]
                p11 = pixels[y_next * width + x_next]
                p10 = pixels[y_curr * width + x_next]
                p01 = pixels[y_next * width + x_curr]
                
                r_val = abs(p00[0] - p11[0]) + abs(p10[0] - p01[0])
                g_val = abs(p00[1] - p11[1]) + abs(p10[1] - p01[1])
                b_val = abs(p00[2] - p11[2]) + abs(p10[2] - p01[2])
                
                result.append((max(0, min(255, r_val)), max(0, min(255, g_val)), max(0, min(255, b_val))))
            else:
                p00 = pixels[y_curr * width + x_curr]
                p11 = pixels[y_next * width + x_next]
                p10 = pixels[y_curr * width + x_next]
                p01 = pixels[y_next * width + x_curr]
                
                v = abs(p00 - p11) + abs(p10 - p01)
                result.append(max(0, min(255, v)))
                
    return result

def parse_offsets(offset_str):
    offsets = []
    for item in offset_str.split(";"):
        item = item.strip()
        if not item:
            continue
        parts = item.split(",")
        if len(parts) != 2:
            raise ValueError(f"Invalid offset '{item}'. Expected format: dx,dy;dx,dy")
        offsets.append((int(parts[0]), int(parts[1])))
    if not offsets:
        raise ValueError("Offset list cannot be empty.")
    return offsets

def parse_hmt_offsets(hmt_str):
    if "|" in hmt_str:
        parts = hmt_str.split("|")
        if len(parts) != 2:
            raise ValueError("Invalid HMT format. Expected: B1:dx,dy;...|B2:dx,dy;...")
        b1_raw = parts[0].split(":", 1)[1] if ":" in parts[0] else parts[0]
        b2_raw = parts[1].split(":", 1)[1] if ":" in parts[1] else parts[1]
        return parse_offsets(b1_raw), parse_offsets(b2_raw)
    b1 = parse_offsets(hmt_str)
    b1_set = set(b1)
    b2 = [(dx, dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dx, dy) not in b1_set]
    return b1, b2

def pack_to_bitrows(pixels, width, height, threshold=128):
    bitrows = [0] * height
    is_rgb = isinstance(pixels[0], tuple)
    for y in range(height):
        row_val = 0
        row_offset = y * width
        for x in range(width):
            p = pixels[row_offset + x]
            val = (p[0] + p[1] + p[2]) // 3 if is_rgb else p
            if val >= threshold:
                row_val |= (1 << (width - 1 - x))
        bitrows[y] = row_val
    return bitrows

def unpack_from_bitrows(bitrows, width, height, mode):
    fg = (255, 255, 255) if mode == "RGB" else 255
    bg = (0, 0, 0) if mode == "RGB" else 0
    result = [bg] * (width * height)
    for y in range(height):
        row_val = bitrows[y]
        if row_val == 0:
            continue
        row_offset = y * width
        for x in range(width):
            if (row_val >> (width - 1 - x)) & 1:
                result[row_offset + x] = fg
    return result

def _shift_row(row_val, dx, width, row_mask, fill_one=False):
    if dx == 0:
        return row_val & row_mask
    if abs(dx) >= width:
        return row_mask if fill_one else 0
    if dx > 0:
        shifted = (row_val << dx) & row_mask
        if fill_one:
            shifted |= ((1 << dx) - 1)
        return shifted
    else:
        s = -dx
        shifted = row_val >> s
        if fill_one:
            shifted |= ((1 << s) - 1) << (width - s)
        return shifted & row_mask

def morph_dilate_bitrows(bitrows, width, height, offsets):
    row_mask = (1 << width) - 1
    out = [0] * height
    for dx, dy in offsets:
        src_dx = -dx
        src_dy = -dy
        for y in range(height):
            sy = y + src_dy
            if 0 <= sy < height:
                out[y] |= _shift_row(bitrows[sy], src_dx, width, row_mask, fill_one=False)
    return out

def morph_erode_bitrows(bitrows, width, height, offsets):
    row_mask = (1 << width) - 1
    out = [row_mask] * height
    for dx, dy in offsets:
        for y in range(height):
            sy = y + dy
            if 0 <= sy < height:
                out[y] &= _shift_row(bitrows[sy], dx, width, row_mask, fill_one=False)
            else:
                out[y] = 0
    return out

def morph_open_bitrows(bitrows, width, height, offsets):
    eroded = morph_erode_bitrows(bitrows, width, height, offsets)
    return morph_dilate_bitrows(eroded, width, height, offsets)

def morph_close_bitrows(bitrows, width, height, offsets):
    dilated = morph_dilate_bitrows(bitrows, width, height, offsets)
    return morph_erode_bitrows(dilated, width, height, offsets)

def morph_hmt_bitrows(bitrows, width, height, b1_offsets, b2_offsets):
    row_mask = (1 << width) - 1
    complement = [(~r) & row_mask for r in bitrows]
    hit = morph_erode_bitrows(bitrows, width, height, b1_offsets)
    miss = morph_erode_bitrows(complement, width, height, b2_offsets)
    return [h & m for h, m in zip(hit, miss)]

def doDilate(pixels, width, height, mode, offsets_param):
    offsets = parse_offsets(offsets_param)
    bitrows = pack_to_bitrows(pixels, width, height)
    res_bits = morph_dilate_bitrows(bitrows, width, height, offsets)
    return unpack_from_bitrows(res_bits, width, height, mode)

def doErode(pixels, width, height, mode, offsets_param):
    offsets = parse_offsets(offsets_param)
    bitrows = pack_to_bitrows(pixels, width, height)
    res_bits = morph_erode_bitrows(bitrows, width, height, offsets)
    return unpack_from_bitrows(res_bits, width, height, mode)

def doOpen(pixels, width, height, mode, offsets_param):
    offsets = parse_offsets(offsets_param)
    bitrows = pack_to_bitrows(pixels, width, height)
    res_bits = morph_open_bitrows(bitrows, width, height, offsets)
    return unpack_from_bitrows(res_bits, width, height, mode)

def doClose(pixels, width, height, mode, offsets_param):
    offsets = parse_offsets(offsets_param)
    bitrows = pack_to_bitrows(pixels, width, height)
    res_bits = morph_close_bitrows(bitrows, width, height, offsets)
    return unpack_from_bitrows(res_bits, width, height, mode)

def doHMT(pixels, width, height, mode, hmt_param):
    b1, b2 = parse_hmt_offsets(hmt_param)
    bitrows = pack_to_bitrows(pixels, width, height)
    res_bits = morph_hmt_bitrows(bitrows, width, height, b1, b2)
    return unpack_from_bitrows(res_bits, width, height, mode)

def doMorphM1(pixels, width, height, mode, variant_idx, offsets_param=None):
    v = int(variant_idx)
    if v not in (1, 2, 3):
        raise ValueError("M1 sub-operation must be 1 ((A+B)\\A), 2 (A\\(A-B)), or 3 ((A+B)\\(A-B)).")

    if offsets_param:
        offsets = parse_offsets(offsets_param)
    else:
        offsets = [(dx, dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1)]

    row_mask = (1 << width) - 1
    A = pack_to_bitrows(pixels, width, height)

    if v == 1:
        dilated = morph_dilate_bitrows(A, width, height, offsets)
        res_bits = [d & (~a & row_mask) for d, a in zip(dilated, A)]
    elif v == 2:
        eroded = morph_erode_bitrows(A, width, height, offsets)
        res_bits = [a & (~e & row_mask) for a, e in zip(A, eroded)]
    else:
        dilated = morph_dilate_bitrows(A, width, height, offsets)
        eroded = morph_erode_bitrows(A, width, height, offsets)
        res_bits = [d & (~e & row_mask) for d, e in zip(dilated, eroded)]

    return unpack_from_bitrows(res_bits, width, height, mode)


## R1
def _parse_seeds(seeds_param, width, height):
    """
    Parse flexible seed specification:
      - 'auto'          : full-image automatic seeding (every unvisited pixel starts a region)
      - 'grid:STEP'     : uniform grid of seeds spaced by STEP pixels (e.g., 'grid:32')
      - 'x,y' or 'x1,y1;x2,y2;...' : manual seed coordinates
    Returns (seed_list, auto_full_image).
    """
    spec = str(seeds_param).strip().lower()
    if spec == "auto":
        return [], True

    if spec.startswith("grid:"):
        step = int(spec.split(":", 1)[1])
        if step <= 0:
            raise ValueError("Grid step must be a positive integer.")
        seeds = []
        offset = step // 2
        for y in range(offset, height, step):
            for x in range(offset, width, step):
                seeds.append((x, y))
        if not seeds:
            seeds.append((width // 2, height // 2))
        return seeds, False

    seeds = []
    for pair in spec.split(";"):
        pair = pair.strip()
        if not pair:
            continue
        parts = pair.split(",")
        if len(parts) != 2:
            raise ValueError(f"Invalid seed format '{pair}'. Expected 'x,y' or 'x1,y1;x2,y2'.")
        sx, sy = int(parts[0]), int(parts[1])
        if not (0 <= sx < width and 0 <= sy < height):
            raise ValueError(f"Seed ({sx}, {sy}) is out of image bounds ({width}x{height}).")
        seeds.append((sx, sy))

    if not seeds:
        raise ValueError("At least one seed must be provided (or use 'auto' / 'grid:STEP').")
    return seeds, False


# (R1) Image Segmentation: Region Growing & Merging
def _parse_seeds(seeds_param, width, height):
    # Convert input to string and make it lowercase
    spec = str(seeds_param).strip().lower()

    # Case 1: Automatic full-image segmentation
    if spec == "auto":
        return [], True

    # Case 2: Uniform grid of seeds
    if spec.startswith("grid:"):
        step = int(spec.split(":", 1)[1])
        if step <= 0:
            raise ValueError("Grid step must be a positive integer.")

        seeds = []
        # Start at half-step so seeds are centered in each grid cell rather than on the border
        offset = step // 2
        for y in range(offset, height, step):
            for x in range(offset, width, step):
                seeds.append((x, y))

        # Fallback: if the image is smaller than the offset, place one seed at the center
        if not seeds:
            seeds.append((width // 2, height // 2))
        return seeds, False

    # Case 3: Manual seed coordinates separated by semicolons
    seeds = []
    for pair in spec.split(";"):
        pair = pair.strip()
        if not pair:
            # Skip empty entries
            continue
        parts = pair.split(",")
        if len(parts) != 2:
            raise ValueError(f"Invalid seed format '{pair}'. Expected 'x,y' or 'x1,y1;x2,y2'.")

        sx, sy = int(parts[0]), int(parts[1])
        # Ensure the seed lies inside the image boundaries
        if not (0 <= sx < width and 0 <= sy < height):
            raise ValueError(f"Seed ({sx}, {sy}) is out of image bounds ({width}x{height}).")
        seeds.append((sx, sy))

    if not seeds:
        raise ValueError("At least one seed must be provided (or use 'auto' / 'grid:STEP').")
    return seeds, False


# (R1) Image Segmentation: Region Growing & Merging
def doRegionGrowing(pixels, width, height, threshold_param, conn_param="8", seeds_param="auto", merge_param="0", criterion="mean"):
    # 1. Validate and convert user parameters
    threshold = float(threshold_param)
    if threshold < 0:
        raise ValueError("Segmentation threshold must be non-negative.")

    connectivity = int(conn_param)
    if connectivity not in (4, 8):
        raise ValueError("Connectivity must be 4 or 8.")

    merge_threshold = float(merge_param)
    if merge_threshold < 0:
        raise ValueError("Merge threshold must be non-negative.")

    criterion = str(criterion).strip().lower()
    if criterion not in ("mean", "seed", "neighbor"):
        raise ValueError("Criterion must be one of: 'mean', 'seed', 'neighbor'.")

    # Parse seed mode ('auto', 'grid:STEP', or manual 'x,y;...')
    seeds, auto_full = _parse_seeds(seeds_param, width, height)

    # Detect whether the image is RGB or Grayscale
    is_rgb = isinstance(pixels[0], tuple)
    total_pixels = width * height

    # 2. Allocate compact data structures
    # Flat 1D array storing the region ID of each pixel (-1 means unvisited)
    labels = array('i', [-1]) * total_pixels

    # Precompute squared thresholds for fast RGB Euclidean distance comparisons
    thresh_sq = threshold * threshold
    merge_thresh_sq = merge_threshold * merge_threshold

    # Neighbor offsets for 4-connectivity or 8-connectivity
    if connectivity == 4:
        neighbors = ((-1, 0), (1, 0), (0, -1), (0, 1))
    else:
        neighbors = (
            (-1, 0), (1, 0), (0, -1), (0, 1),
            (-1, -1), (1, -1), (-1, 1), (1, 1),
        )

    # Per-region statistics: pixel count and sum of pixel values
    reg_counts = []
    if is_rgb:
        reg_sum_r = []
        reg_sum_g = []
        reg_sum_b = []
    else:
        reg_sums = []

    # 3. Helper function: grow a single region from one seed pixel (BFS)
    def grow_from_seed(sx, sy, region_id):
        seed_idx = sy * width + sx
        # Skip if this seed pixel already belongs to an existing region
        if labels[seed_idx] != -1:
            return False

        # Assign the seed pixel to the new region and initialize running statistics
        labels[seed_idx] = region_id
        seed_val = pixels[seed_idx]
        count = 1

        if is_rgb:
            sr, sg, sb = float(seed_val[0]), float(seed_val[1]), float(seed_val[2])
        else:
            sv = float(seed_val)

        # Iterative Breadth-First Search (BFS) queue initialized with the seed
        queue = deque([(sx, sy)])

        while queue:
            # Pop the oldest pixel in the frontier
            cx, cy = queue.popleft()
            curr_val = pixels[cy * width + cx]

            # Select the reference value based on the chosen homogeneity criterion:
            #   - 'mean'     : compare candidate against the region's current average
            #   - 'seed'     : compare candidate against the original seed pixel
            #   - 'neighbor' : compare candidate against the adjacent pixel (cx, cy)
            if criterion == "mean":
                if is_rgb:
                    ref_r = sr / count
                    ref_g = sg / count
                    ref_b = sb / count
                else:
                    ref_v = sv / count
            elif criterion == "seed":
                if is_rgb:
                    ref_r, ref_g, ref_b = seed_val[0], seed_val[1], seed_val[2]
                else:
                    ref_v = seed_val
            else:
                if is_rgb:
                    ref_r, ref_g, ref_b = curr_val[0], curr_val[1], curr_val[2]
                else:
                    ref_v = curr_val

            # Inspect all 4 or 8 neighbors of the current pixel
            for dx, dy in neighbors:
                nx = cx + dx
                ny = cy + dy
                # Check image bounds
                if 0 <= nx < width and 0 <= ny < height:
                    n_idx = ny * width + nx
                    # Skip already assigned pixels
                    if labels[n_idx] != -1:
                        continue

                    cand = pixels[n_idx]
                    if is_rgb:
                        # Compute squared Euclidean color distance in RGB space
                        dr = cand[0] - ref_r
                        dg = cand[1] - ref_g
                        db = cand[2] - ref_b
                        if (dr * dr + dg * dg + db * db) <= thresh_sq:
                            # Accept pixel into the region and update running sums
                            labels[n_idx] = region_id
                            sr += cand[0]
                            sg += cand[1]
                            sb += cand[2]
                            count += 1
                            queue.append((nx, ny))
                    else:
                        # Compute absolute intensity difference in Grayscale
                        if abs(cand - ref_v) <= threshold:
                            # Accept pixel into the region and update running sum
                            labels[n_idx] = region_id
                            sv += cand
                            count += 1
                            queue.append((nx, ny))

        # Save final statistics for this region
        reg_counts.append(count)
        if is_rgb:
            reg_sum_r.append(sr)
            reg_sum_g.append(sg)
            reg_sum_b.append(sb)
        else:
            reg_sums.append(sv)
        return True

    # 4. STAGE 1: Region growing from seed regions
    next_region_id = 0
    if auto_full:
        # Automatic mode: every unvisited pixel starts a new region until the whole image is covered
        for y in range(height):
            row_off = y * width
            for x in range(width):
                if labels[row_off + x] == -1:
                    if grow_from_seed(x, y, next_region_id):
                        next_region_id += 1
    else:
        # Manual or Grid mode: grow only from the specified seed coordinates
        for sx, sy in seeds:
            if grow_from_seed(sx, sy, next_region_id):
                next_region_id += 1

    # 5. STAGE 2: Post-growing region merging via Union-Find (if merge_threshold > 0)
    num_regions = next_region_id
    # Disjoint Set Union : initially every region is its own root parent
    parent = array('i', range(num_regions))

    def find_root(r):
        # Find the root representative of region r with path halving
        while parent[r] != r:
            parent[r] = parent[parent[r]]
            r = parent[r]
        return r

    if num_regions > 1 and merge_threshold > 0:
        # Step 5a: Collect all unique pairs of adjacent regions in a single pass over the image
        # Checking right and bottom neighbors finds every adjacency
        adj_pairs = set()
        for y in range(height):
            row_off = y * width
            for x in range(width):
                r1 = labels[row_off + x]
                if r1 == -1:
                    continue
                if x + 1 < width:
                    r2 = labels[row_off + x + 1]
                    if r2 != -1 and r1 != r2:
                        adj_pairs.add((r1, r2) if r1 < r2 else (r2, r1))
                if y + 1 < height:
                    next_off = row_off + width
                    r2 = labels[next_off + x]
                    if r2 != -1 and r1 != r2:
                        adj_pairs.add((r1, r2) if r1 < r2 else (r2, r1))
                    if connectivity == 8:
                        if x + 1 < width:
                            r2 = labels[next_off + x + 1]
                            if r2 != -1 and r1 != r2:
                                adj_pairs.add((r1, r2) if r1 < r2 else (r2, r1))
                        if x - 1 >= 0:
                            r2 = labels[next_off + x - 1]
                            if r2 != -1 and r1 != r2:
                                adj_pairs.add((r1, r2) if r1 < r2 else (r2, r1))

        # Step 5b: Merge adjacent regions whose mean intensities/colors are within merge_threshold
        for r1, r2 in adj_pairs:
            root1 = find_root(r1)
            root2 = find_root(r2)
            if root1 == root2:
                # Already merged into the same group
                continue

            c1, c2 = reg_counts[root1], reg_counts[root2]
            if is_rgb:
                dr = (reg_sum_r[root1] / c1) - (reg_sum_r[root2] / c2)
                dg = (reg_sum_g[root1] / c1) - (reg_sum_g[root2] / c2)
                db = (reg_sum_b[root1] / c1) - (reg_sum_b[root2] / c2)
                should_merge = (dr * dr + dg * dg + db * db) <= merge_thresh_sq
            else:
                should_merge = abs((reg_sums[root1] / c1) - (reg_sums[root2] / c2)) <= merge_threshold

            if should_merge:
                # Union by size: attach the smaller region to the larger one and combine statistics
                if c1 < c2:
                    root1, root2 = root2, root1
                parent[root2] = root1
                reg_counts[root1] += reg_counts[root2]
                if is_rgb:
                    reg_sum_r[root1] += reg_sum_r[root2]
                    reg_sum_g[root1] += reg_sum_g[root2]
                    reg_sum_b[root1] += reg_sum_b[root2]
                else:
                    reg_sums[root1] += reg_sums[root2]

    # 6. Build the output image
    region_output = {}
    unique_roots = set()
    for r in range(num_regions):
        root = find_root(r)
        unique_roots.add(root)
        if root not in region_output:
            cnt = reg_counts[root]
            if is_rgb:
                region_output[root] = (
                    max(0, min(255, int(round(reg_sum_r[root] / cnt)))),
                    max(0, min(255, int(round(reg_sum_g[root] / cnt)))),
                    max(0, min(255, int(round(reg_sum_b[root] / cnt)))),
                )
            else:
                region_output[root] = max(0, min(255, int(round(reg_sums[root] / cnt))))

    # Unassigned pixels remain black
    bg_val = (0, 0, 0) if is_rgb else 0
    result = [bg_val if lbl == -1 else region_output[find_root(lbl)] for lbl in labels]

    # Print summary of initial vs. merged region counts for evaluation and reporting
    print(
        f"[R1 REGROW] Seeds: {seeds_param} | Conn: {connectivity} | "
        f"Regions: {num_regions} -> Merged: {len(unique_roots)}"
    )
    return result

def printHelp():
    print("""
Image Processing Application

Usage:
    python myWonderfulImProcApp.py --brightness VALUE images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --contrast VALUE images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --negative images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --hflip images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --vflip images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --dflip images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --shrink VALUE images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --enlarge VALUE images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --min WINDOW_SIZE images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --max WINDOW_SIZE images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --adaptive SMAX images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --mse images_input\original.bmp images_input\compared.bmp
    python myWonderfulImProcApp.py --pmse images_input\original.bmp images_input\compared.bmp
    python myWonderfulImProcApp.py --snr images_input\original.bmp images_input\compared.bmp
    python myWonderfulImProcApp.py --psnr images_input\original.bmp images_input\compared.bmp
    python myWonderfulImProcApp.py --md images_input\original.bmp images_input\compared.bmp
    python myWonderfulImProcApp.py --histogram images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --hexponent GMIN GMAX images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --cmean images_input\input.bmp
    python myWonderfulImProcApp.py --cvariance images_input\input.bmp
    python myWonderfulImProcApp.py --cstdev images_input\input.bmp
    python myWonderfulImProcApp.py --cvarcoi images_input\input.bmp
    python myWonderfulImProcApp.py --casyco images_input\input.bmp
    python myWonderfulImProcApp.py --cflaco images_input\input.bmp
    python myWonderfulImProcApp.py --cvarcoii images_input\input.bmp
    python myWonderfulImProcApp.py --centropy images_input\input.bmp
    python myWonderfulImProcApp.py --slaplace images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --orobertsii images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --dilate OFFSETS images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --erode OFFSETS images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --open OFFSETS images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --close OFFSETS images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --hmt HMT_OFFSETS images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --morphm1 OP [OFFSETS] images_input\input.bmp images_output\output.bmp
    python myWonderfulImProcApp.py --regrow THRESHOLD [CONN] [SEEDS] [MERGE_THRESH] images_input\input.bmp images_output\output.bmp

Commands:
    --brightness VALUE      : Modify brightness by adding VALUE to each pixel channel.
    --contrast VALUE        : Modify contrast using a linear factor.
    --negative              : Invert each pixel channel.
    --hflip                 : Flip the image horizontally.
    --vflip                 : Flip the image vertically.
    --dflip                 : Flip the image diagonally.
    --shrink VALUE          : Shrink the image by an integer factor.
    --enlarge VALUE         : Enlarge the image by an integer factor.
    --min WINDOW_SIZE       : Apply Minimum filter (odd window size).
    --max WINDOW_SIZE       : Apply Maximum filter (odd window size).
    --adaptive SMAX         : Apply Adaptive Median filter (odd max window size).
    --mse                   : Mean square error
    --pmse                  : Peak mean square error
    --snr                   : Signal to noise ratio [dB]
    --psnr                  : Peak signal to noise ratio [dB]
    --md                    : Maximum difference
    --histogram             : Generate and save a 256x200 image of the histogram.
    --hexponent GMIN GMAX   : Apply Exponential final probability density function (auto alpha, HSV for RGB).
    --cmean                 : Image characteristic: Mean
    --cvariance             : Image characteristic: Variance
    --cstdev                : Image characteristic: Standard deviation
    --cvarcoi               : Image characteristic: Variation coefficient I
    --casyco                : Image characteristic: Asymmetry coefficient
    --cflaco                : Image characteristic: Flattening coefficient
    --cvarcoii              : Image characteristic: Variation coefficient II
    --centropy              : Image characteristic: Information source entropy
    --slaplace              : Extract details using optimized -8 Laplacian linear filter.
    --orobertsii            : Non-linear filtration using Roberts operator II.
    --dilate OFFSETS        : Morphological dilation using dx,dy;dx,dy offsets.
    --erode OFFSETS         : Morphological erosion using dx,dy;dx,dy offsets.
    --open OFFSETS          : Morphological opening using dx,dy;dx,dy offsets.
    --close OFFSETS         : Morphological closing using dx,dy;dx,dy offsets.
    --hmt HMT_OFFSETS       : Hit-or-Miss transform using B1:dx,dy;...|B2:dx,dy;...
    --morphm1 OP [OFFSETS]  : Variant M1 boundary/gradient extraction (OP: 1=(A+B)\A, 2=A\(A-B), 3=(A+B)\(A-B)).
    --regrow THRESH [...]   : Region growing segmentation. Optional args: CONN (4|8, default 8), SEEDS (auto or x,y;x,y), MERGE_THRESH (default 0).
    
    --help                  : Display this help message.
""")

###########################
# HERE THE MAIN PART STARTS
###########################

def main():

    if len(sys.argv) == 1:
        print("No command line parameters given.")
        print("Use --help for available commands.")
        return

    if sys.argv[1] == "--help":
        printHelp()
        return

    command = sys.argv[1]
    
    metric_commands = ("--mse", "--pmse", "--snr", "--psnr", "--md")
    char_commands = (
        "--cmean", "--cvariance", "--cstdev", "--cvarcoi",
        "--casyco", "--cflaco", "--cvarcoii", "--centropy"
    )

    if command in ("--brightness", "--contrast", "--shrink", "--enlarge", "--min", "--max", "--adaptive", "--dilate", "--erode", "--open", "--close", "--hmt"):
        if len(sys.argv) != 5:
            print("Usage: command PARAM input.bmp output.bmp")
            return
        param = sys.argv[2]
        input_file = sys.argv[3]
        output_file = sys.argv[4]

    elif command == "--morphm1":
        if len(sys.argv) == 5:
            param = (sys.argv[2], None)
            input_file = sys.argv[3]
            output_file = sys.argv[4]
        elif len(sys.argv) == 6:
            param = (sys.argv[2], sys.argv[3])
            input_file = sys.argv[4]
            output_file = sys.argv[5]
        else:
            print("Usage: --morphm1 OP [OFFSETS] input.bmp output.bmp")
            return

    # --- R1 PART: CLI argument parsing for --regrow ---
    elif command == "--regrow":
        if len(sys.argv) == 5:
            param = (sys.argv[2], "8", "auto", "0")
            input_file = sys.argv[3]
            output_file = sys.argv[4]
        elif len(sys.argv) == 6:
            param = (sys.argv[2], sys.argv[3], "auto", "0")
            input_file = sys.argv[4]
            output_file = sys.argv[5]
        elif len(sys.argv) == 7:
            param = (sys.argv[2], sys.argv[3], sys.argv[4], "0")
            input_file = sys.argv[5]
            output_file = sys.argv[6]
        elif len(sys.argv) == 8:
            param = (sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
            input_file = sys.argv[6]
            output_file = sys.argv[7]
        else:
            print("Usage: --regrow THRESHOLD [CONN] [SEEDS] [MERGE_THRESH] input.bmp output.bmp")
            return

    elif command == "--hexponent":
        if len(sys.argv) != 6:
            print("Usage: --hexponent GMIN GMAX input.bmp output.bmp")
            return
        param = (sys.argv[2], sys.argv[3])
        input_file = sys.argv[4]
        output_file = sys.argv[5]

    elif command in ("--negative", "--hflip", "--vflip", "--dflip", "--slaplace", "--histogram", "--orobertsii"):
        if len(sys.argv) != 4:
            print(f"Usage: {command} input.bmp output.bmp")
            return
        param = None
        input_file = sys.argv[2]
        output_file = sys.argv[3]
        
    elif command in metric_commands:
        if len(sys.argv) != 4:
            print(f"Usage: {command} original_image.bmp compared_image.bmp")
            return
        param = None
        input_file = sys.argv[2]
        output_file = sys.argv[3]

    elif command in char_commands:
        if len(sys.argv) != 3:
            print(f"Usage: {command} input.bmp")
            return
        param = None
        input_file = sys.argv[2]
        output_file = None
    else:
        print("Unknown command:", command)
        print("Use --help for available commands.")
        return

    try:
        with Image.open(input_file) as image:
            is_binary_input = (image.mode == "1")
            mode = "L" if image.mode in ("1", "L") else "RGB"
            image = image.convert(mode)
            width, height = image.size
            pixels = list(image.getdata())

        if command in metric_commands:
            with Image.open(output_file) as image2:
                image2 = image2.convert(mode)
                if image2.size != (width, height):
                    raise ValueError("Images must have the exact same dimensions for comparison.")
                pixels2 = list(image2.getdata())
                
            if command == "--mse":
                result = doMSE(pixels, pixels2)
            elif command == "--pmse":
                result = doPMSE(pixels, pixels2)
            elif command == "--snr":
                result = doSNR(pixels, pixels2)
            elif command == "--psnr":
                result = doPSNR(pixels, pixels2)
            elif command == "--md":
                result = doMD(pixels, pixels2)
                
            print(f"[{command.upper()}] Result: {result}")
            return

        if command in char_commands:
            if command == "--cmean":
                result = doCMean(pixels)
            elif command == "--cvariance":
                result = doCVariance(pixels)
            elif command == "--cstdev":
                result = doCStdev(pixels)
            elif command == "--cvarcoi":
                result = doCVarCoI(pixels)
            elif command == "--casyco":
                result = doCAsyCo(pixels)
            elif command == "--cflaco":
                result = doCFlaCo(pixels)
            elif command == "--cvarcoii":
                result = doCVarCoII(pixels)
            elif command == "--centropy":
                result = doCEntropy(pixels)

            if isinstance(result, tuple):
                print(f"[{command.upper()}] Result (R, G, B): ({result[0]:.4f}, {result[1]:.4f}, {result[2]:.4f})")
            else:
                print(f"[{command.upper()}] Result: {result:.4f}")
            return

        t_start = time.perf_counter()
        if command == "--brightness":
            pixels = doBrightness(pixels, param)
        elif command == "--contrast":
            pixels = doContrast(pixels, param)
        elif command == "--negative":
            pixels = doNegative(pixels)
        elif command == "--hflip":
            pixels = doHflip(pixels, width, height)
        elif command == "--vflip":
            pixels = doVflip(pixels, width, height)
        elif command == "--dflip":
            pixels = doDflip(pixels, width, height)
        elif command == "--shrink":
            pixels, width, height = doShrink(pixels, width, height, param)
        elif command == "--enlarge":
            pixels, width, height = doEnlarge(pixels, width, height, param)
        elif command == "--min":
            pixels = doMin(pixels, width, height, param)
        elif command == "--max":
            pixels = doMax(pixels, width, height, param)
        elif command == "--adaptive":
            pixels = doAdaptive(pixels, width, height, param)
        elif command == "--hexponent":
            pixels = doHexponent(pixels, param[0], param[1])
        elif command == "--histogram":
            pixels, width, height = doHistogram(pixels)
        elif command == "--slaplace":
            pixels = doLaplaceOptimized(pixels, width, height)
        elif command == "--orobertsii":
            pixels = doRobertsII(pixels, width, height)
        elif command == "--dilate":
            pixels = doDilate(pixels, width, height, mode, param)
        elif command == "--erode":
            pixels = doErode(pixels, width, height, mode, param)
        elif command == "--open":
            pixels = doOpen(pixels, width, height, mode, param)
        elif command == "--close":
            pixels = doClose(pixels, width, height, mode, param)
        elif command == "--hmt":
            pixels = doHMT(pixels, width, height, mode, param)
        elif command == "--morphm1":
            pixels = doMorphM1(pixels, width, height, mode, param[0], param[1])
        # --- R1 PART: Execute region growing segmentation ---
        elif command == "--regrow":
            pixels = doRegionGrowing(pixels, width, height, param[0], param[1], param[2], param[3])
        elapsed = time.perf_counter() - t_start


        result_img = Image.new(mode, (width, height))
        result_img.putdata(pixels)
        if is_binary_input and command in ("--dilate", "--erode", "--open", "--close", "--hmt", "--morphm1"):
            result_img = result_img.convert("1")
        result_img.save(output_file, format="BMP")

        print(f"Processing completed successfully in {elapsed:.4f} s.")
        print("Output saved to:", output_file)

    except (OSError, ValueError) as error:
        print("Error:", error)

if __name__ == "__main__":
    main()