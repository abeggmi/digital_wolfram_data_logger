def bytes_to_int(data, i):
    # Extract two bytes from the data starting at index i
    byte1 = data[i]
    byte2 = data[i + 1]

    # Convert bytes to an integer, considering little-endian order
    value = (byte2 << 8) | byte1

    # If the number is signed and the most significant bit is set, convert to negative
    if value & 0x8000:  # Check if the highest bit is set for a signed 16-bit integer
        value -= 65536

    return value
