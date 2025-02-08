import base64

def crc16(data: bytes) -> int:
    crc = 0x0000
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = (crc << 1) ^ 0x1021
            else:
                crc <<= 1
            crc &= 0xFFFF
    return crc

def raw_address_to_user_friendly(raw_address: str, bounceable: bool = True) -> str:
    # Split the raw address into workchain and hash parts
    try:
        workchain_str, hex_hash = raw_address.split(':')
        workchain = int(workchain_str)
    except ValueError:
        raise ValueError("Invalid raw address format. Expected 'workchain:hex_hash'.")
    
    # Convert hex hash to bytes
    hash_bytes = bytes.fromhex(hex_hash)
    if len(hash_bytes) != 32:
        raise ValueError("Invalid hash length. Must be 64 hex characters.")
    
    # Determine the tag based on workchain and bounceable flag
    if workchain == -1:
        tag = 0x11 if bounceable else 0x51  # Bounceable or non-bounceable, mainnet
    else:
        tag = 0x11 if bounceable else 0x51  # Bounceable or non-bounceable, mainnet
    
    # Convert workchain to a signed byte
    workchain_byte = workchain.to_bytes(1, byteorder='big', signed=True)
    
    # Prepare the data for CRC calculation (tag + workchain + hash)
    data = bytes([tag]) + workchain_byte + hash_bytes
    
    # Compute CRC16 checksum
    checksum = crc16(data)
    
    # Combine data and checksum (big-endian)
    full_data = data + checksum.to_bytes(2, byteorder='big')
    
    # Base64url encode without padding
    encoded = base64.urlsafe_b64encode(full_data).decode('utf-8').rstrip('=')
    
    return encoded

# Test cases
if __name__ == "__main__":
    test_cases = {
        "-1:0000000000000000000000000000000000000000000000000000000000000000": "Ef8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADAU",
        "-1:3333333333333333333333333333333333333333333333333333333333333333": "Ef8zMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzM0vF",
        "-1:5555555555555555555555555555555555555555555555555555555555555555": "Ef9VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVbxn",
        "0:00A017ADF23325DB6A3F53EFE9FA660CCB6B53579A9C9412CE73ACBD45185F81": "UQAAoBet8jMl22o_U-_p-mYMy2tTV5qclBLOc6y9RRhfgeUF",
        "0:0CAC88D92F38DFC23F86EAD057C9D2BD2690B8175055082606F32F604FB9576F": "UQAMrIjZLzjfwj-G6tBXydK9JpC4F1BVCCYG8y9gT7lXb3Lp",
        "0:1828512893669723C29C2057A4EDC5B2846BC0C5A3E803982EFC9486278768A5": "UQAYKFEok2aXI8KcIFek7cWyhGvAxaPoA5gu_JSGJ4dopbZg",
        "0:19E3CE1F943BE95A09C80B0D11E1D49CC6ED1FE5DD57C88AF269B62C5240EBCB": "UQAZ484flDvpWgnICw0R4dScxu0f5d1XyIryabYsUkDrywVv",
        "0:26B44C07FD1034DD4C247AE9A2A814EFDDB161E626CFEABD67530B5DB97642A4": "UQAmtEwH_RA03UwkeumiqBTv3bFh5ibP6r1nUwtduXZCpEOL",
        "0:3899FAD5E3938422E4F224A0D07B8D455F55F45C3F083C9F5461BED3A6EDE02B": "UQA4mfrV45OEIuTyJKDQe41FX1X0XD8IPJ9UYb7Tpu3gK6kO",
        "0:3F8DCAFC06C797FA7D6E24051710D04863D8D47BF51135616A73C4C35526AEE2": "UQA_jcr8BseX-n1uJAUXENBIY9jUe_URNWFqc8TDVSau4tjm",
        "0:47651812B37485B177F8B3D4EB85C772E9E23A163A7DB92DE7AD1665626C4A61": "EQBHZRgSs3SFsXf4s9Trhcdy6eI6Fjp9uS3nrRZlYmxKYUi3",
        "0:5229CA71AB26ED9EFE0521E47227741E1A9EBA3D05C675DC68E745880D706785": "UQBSKcpxqybtnv4FIeRyJ3QeGp66PQXGddxo50WIDXBnhRdk",
        "0:A8A40BCE6601308111E649D01A521E41E64350AE8AEDCDA62A1094222B92FE19": "UQCopAvOZgEwgRHmSdAaUh5B5kNQrortzaYqEJQiK5L-Gaen"
    }
    
    for raw_addr, expected in test_cases.items():
        try:
            # Determine if the address should be bounceable or non-bounceable
            bounceable = expected.startswith("Ef") or expected.startswith("EQB")
            output = raw_address_to_user_friendly(raw_addr, bounceable=bounceable)
            assert output == expected, f"Test failed for {raw_addr}. Expected {expected}, got {output}"
            print(f"Test passed for {raw_addr} \n user_friendly: {output}")
        except Exception as e:
            print(f"Error for {raw_addr}: {e}")