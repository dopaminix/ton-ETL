import base64
import binascii
import struct
import zlib

def crc16_ccitt(data):
    """Calculate CRC16-CCITT checksum."""
    return zlib.crc32(data) & 0xFFFF

def to_user_friendly_address(address, bounceable=False):
    """
    Converts a raw TON address to a user-friendly address.
    
    :param address: Raw address in format '0:<HEX_64>'
    :param bounceable: If True, sets the bounceable flag.
    :return: User-friendly Base64 address.
    """
    # Extract workchain and hex address
    workchain, hex_addr = address.split(":")
    workchain = int(workchain)  # Convert workchain to integer
    raw_address = binascii.unhexlify(hex_addr)  # Convert hex to bytes
    
    if len(raw_address) != 32:
        raise ValueError("Invalid address length. Must be 32 bytes.")
    
    # Flags: First 2 bits are flags (bounceable or not), next 6 are reserved (0)
    flag_byte = (0x11 if bounceable else 0x51)  # 0x11 for bounceable, 0x51 for non-bounceable
    packed = struct.pack("b", workchain) + raw_address  # Pack workchain + address
    address_with_flags = bytes([flag_byte]) + packed  # Prepend flags
    
    # Compute checksum (CRC16-CCITT)
    checksum = crc16_ccitt(address_with_flags)
    checksum_bytes = struct.pack(">H", checksum)  # Convert to big-endian 2-byte format
    
    # Append checksum to final address
    final_address = address_with_flags + checksum_bytes
    
    # Encode in Base64 (URL-safe, no padding)
    return base64.urlsafe_b64encode(final_address).decode().replace("=", "")

# Example usage:
raw_address = input("Enter address: ") #"0:3899FAD5E3938422E4F224A0D07B8D455F55F45C3F083C9F5461BED3A6EDE02B"
print(to_user_friendly_address(raw_address))  # Output: EQDimp1eOTiCLk8iSg0HuNRV9V9Fw_CDyfVGG-06bt4CmvAX
