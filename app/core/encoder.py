""" Add a look up for index of each character in base string"""


base_string = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"


def encode(id: int) -> str :
    if id == 0:
        return ""
    res = []
    while id > 0:
        res.append(base_string[id%62])
        id = id//62
    return "".join(res)

def decode(code: str) -> int:
    res = 0
    for char in code[::-1]:
        position_in_base_string = base_string.index(char)
        res += 62^position_in_base_string
    return res

print(decode("hnd"))
print(encode(12345))





