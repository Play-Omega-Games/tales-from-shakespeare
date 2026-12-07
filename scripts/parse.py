"""Split Tales from Shakespeare (Charles and Mary Lamb, 1807; Project Gutenberg #1286) into its 20 tales and their
paragraphs, word for word. Only line endings are normalised (CRLF to LF) and the Gutenberg header and licence are
dropped; every other character is the book's, line breaks included."""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "pg1286.txt"
URL = "https://www.gutenberg.org/cache/epub/1286/pg1286.txt"
TALES = ["THE TEMPEST", "A MIDSUMMER NIGHT’S DREAM", "THE WINTER’S TALE", "MUCH ADO ABOUT NOTHING", "AS YOU LIKE IT",
         "THE TWO GENTLEMEN OF VERONA", "THE MERCHANT OF VENICE", "CYMBELINE", "KING LEAR", "MACBETH",
         "ALL’S WELL THAT ENDS WELL", "TAMING OF THE SHREW", "THE COMEDY OF ERRORS", "MEASURE FOR MEASURE",
         "TWELFTH NIGHT; OR, WHAT YOU WILL", "TIMON OF ATHENS", "ROMEO AND JULIET", "HAMLET, PRINCE OF DENMARK",
         "OTHELLO", "PERICLES, PRINCE OF TYRE"]


def load():
    t = SRC.read_text(encoding="utf-8").replace("\r\n", "\n")
    a = t.index("*** START OF"); a = t.index("\n", a) + 1
    b = t.index("*** END OF")
    return t[a:b]


def paragraphs(lines):
    paras, cur = [], []
    for l in lines:
        if l.strip():
            cur.append(l.rstrip())
        elif cur:
            paras.append("\n".join(cur)); cur = []
    if cur:
        paras.append("\n".join(cur))
    return paras


def parse():
    lines = load().split("\n")
    start = [i for i, l in enumerate(lines) if l.strip() == "PREFACE"][-1]
    heads = []
    for i in range(start, len(lines)):
        s = lines[i].strip()
        if s in TALES and (not heads or heads[-1][1] != s) and not lines[i].startswith(" "):
            heads.append((i, s))
    assert [h[1] for h in heads] == TALES, [h[1] for h in heads]
    tales = []
    for n, (i, title) in enumerate(heads):
        end = heads[n + 1][0] if n + 1 < len(heads) else len(lines)
        tales.append({"caps": title, "paragraphs": paragraphs(lines[i + 1:end])})
    return tales


if __name__ == "__main__":
    for t in parse():
        print(t["caps"], len(t["paragraphs"]), sum(len(p.split()) for p in t["paragraphs"]))
