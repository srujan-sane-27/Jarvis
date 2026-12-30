import getpass
import re
import bcrypt


def normalize(p: str) -> str:
    p = re.sub(r"[^\w\s]", " ", p.lower())
    return re.sub(r"\s+", " ", p).strip()


if __name__ == "__main__":
    code = normalize(getpass.getpass("New passcode: "))
    print(bcrypt.hashpw(code.encode(), bcrypt.gensalt()).decode())
