def text_to_bits(text: str) -> list:
    data = text.encode('utf-8')
    length = len(data)
    full = length.to_bytes(4, 'big') + data
    bits = []
    for byte in full:
        for i in range(8):
            bits.append((byte >> i) & 1)
    return bits

def bits_to_text(bits: list) -> str:
    data = bytearray()
    for i in range(0, len(bits), 8):
        if i + 8 > len(bits):
            break
        byte = 0
        for j in range(8):
            byte |= (bits[i + j] << j)
        data.append(byte)
    
    if len(data) < 4:
        return ""
    
    length = int.from_bytes(data[:4], 'big')
    return data[4:4+length].decode('utf-8')

def embed(bmp_path: str, message: str, output_path: str) -> bool:
    with open(bmp_path, 'rb') as f:
        data = bytearray(f.read())
    
    if data[0:2] != b'BM':
        print("Не BMP файл")
        return False
    
    offset = int.from_bytes(data[10:14], 'little')
    pixels = data[offset:]
    
    bits = text_to_bits(message)
    if len(bits) > len(pixels):
        print(f"Message too big ({len(bits)} > {len(pixels)})")
        return False
    
    for i, bit in enumerate(bits):
        pixels[i] = (pixels[i] & 0xFE) | bit
    
    data[offset:] = pixels
    with open(output_path, 'wb') as f:
        f.write(data)
    
    print(f"Внедрено {len(bits)} бит")
    return True

def extract(bmp_path: str) -> str:
    with open(bmp_path, 'rb') as f:
        data = bytearray(f.read())
    
    if data[0:2] != b'BM':
        return ""
    
    offset = int.from_bytes(data[10:14], 'little')
    pixels = data[offset:]
    
    bits = [pixels[i] & 1 for i in range(len(pixels))]
    return bits_to_text(bits)


if __name__ == "__main__":
    print("1. Внедрить\n2. Извлечь")
    choice = input("> ")
    
    if choice == "1":
        src = input("BMP файл: ")
        msg = input("Сообщение: ")
        dst = input("Выходной файл: ") or "stego.bmp"
        embed(src, msg, dst)
    else:
        src = input("BMP файл: ")
        msg = extract(src)
        print(f"Сообщение: {msg}")