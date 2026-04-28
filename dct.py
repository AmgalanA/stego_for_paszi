"""
Минимальная DCT стеганография для BMP (рабочая)
"""

import numpy as np
from PIL import Image
import cv2

def text_to_bits(text: str) -> list:
    data = text.encode('utf-8')
    full = len(data).to_bytes(4, 'big') + data
    bits = []
    for b in full:
        for i in range(8):
            bits.append((b >> i) & 1)
    return bits

def bits_to_text(bits: list) -> str:
    if len(bits) < 32:
        return ""
    
    # Извлекаем длину
    length_bytes = bytearray()
    for i in range(0, 32, 8):
        if i + 8 > len(bits):
            return ""
        byte = 0
        for j in range(8):
            byte |= (bits[i + j] << j)
        length_bytes.append(byte)
    
    length = int.from_bytes(length_bytes[:4], 'big')
    
    if length <= 0 or length > 10000000:
        return ""
    
    total_bits_needed = 32 + length * 8
    if len(bits) < total_bits_needed:
        return ""
    
    # Извлекаем сообщение
    bytes_data = bytearray()
    for i in range(32, total_bits_needed, 8):
        if i + 8 > len(bits):
            break
        byte = 0
        for j in range(8):
            byte |= (bits[i + j] << j)
        bytes_data.append(byte)
    
    try:
        return bytes_data.decode('utf-8')
    except UnicodeDecodeError:
        return ""

class DCTStego:
    def __init__(self):
        self.qt = np.array([
            [16, 11, 10, 16, 24, 40, 51, 61],
            [12, 12, 14, 19, 26, 58, 60, 55],
            [14, 13, 16, 24, 40, 57, 69, 56],
            [14, 17, 22, 29, 51, 87, 80, 62],
            [18, 22, 37, 56, 68, 109, 103, 77],
            [24, 35, 55, 64, 81, 104, 113, 92],
            [49, 64, 78, 87, 103, 121, 120, 101],
            [72, 92, 95, 98, 112, 100, 103, 99]
        ])
        self.positions = [(1,2), (2,1), (2,2), (1,3), (3,1), (2,3), (3,2), (4,1)]
    
    def embed(self, bmp_path: str, message: str, output_path: str):
        img = Image.open(bmp_path).convert('L')
        arr = np.array(img, dtype=np.float32)
        h, w = arr.shape
        h, w = h - h % 8, w - w % 8
        arr = arr[:h, :w]
        
        bits = text_to_bits(message)
        bit_idx = 0
        
        for i in range(0, h, 8):
            for j in range(0, w, 8):
                if bit_idx >= len(bits):
                    break
                
                block = arr[i:i+8, j:j+8]
                dct = cv2.dct(block)
                dct = np.round(dct / self.qt)
                
                for pos in self.positions:
                    if bit_idx >= len(bits):
                        break
                    
                    coeff = dct[pos]
                    if (int(abs(coeff)) % 2) != bits[bit_idx]:
                        if coeff != 0:
                            dct[pos] = coeff + (1 if coeff > 0 else -1)
                        else:
                            dct[pos] = 1
                    bit_idx += 1
                
                dct = dct * self.qt
                arr[i:i+8, j:j+8] = cv2.idct(dct)
        
        Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(output_path)
    
    def extract(self, bmp_path: str) -> str:
        img = Image.open(bmp_path).convert('L')
        arr = np.array(img, dtype=np.float32)
        h, w = arr.shape
        h, w = h - h % 8, w - w % 8
        arr = arr[:h, :w]
        
        bits = []
        for i in range(0, h, 8):
            for j in range(0, w, 8):
                block = arr[i:i+8, j:j+8]
                dct = cv2.dct(block)
                dct_q = np.round(dct / self.qt)
                
                for pos in self.positions:
                    bits.append(int(abs(dct_q[pos])) % 2)
                    
                    if len(bits) >= 32:
                        result = bits_to_text(bits)
                        if result:
                            return result
        return ""


if __name__ == "__main__":
    dct = DCTStego()
    
    print("1. Embed\n2. Extract")
    c = input("> ")
    
    if c == "1":
        src = input("BMP: ")
        msg = input("Message: ")
        dst = input("Output: ") or "stego.bmp"
        dct.embed(src, msg, dst)
        print("Done")
    else:
        src = input("BMP: ")
        msg = dct.extract(src)
        if msg:
            print(f"Message: {msg}")
        else:
            print("Not found")