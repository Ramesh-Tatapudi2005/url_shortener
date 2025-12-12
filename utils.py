ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def encode_base62(num: int) -> str:
    if num == 0:
        code = ALPHABET[0]
    else:
        s = []
        while num > 0:
            num, rem = divmod(num, 62)
            s.append(ALPHABET[rem])
        s.reverse()
        code = "".join(s)

    if len(code) < 6:
        code = code.rjust(6, ALPHABET[0])

    return code[:8]
