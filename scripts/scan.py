"""List sentences in each part with words worth a second look, for the content review (curation/content.tsv).
Run: python3 scripts/scan.py [tale_no ...] > ../work/scan.txt"""
import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from parse import parse
from parts import split
WORDS = r"kill|killed|murder|slain|slay|slew|stab|dagger|poison|blood|bleed|death|dead|die[sd]?|dying|corpse|grave|tomb|hang|hanged|strangl|smother|drown|suicide|eyes out|put out|pluck|behead|head off|cut off|execut|torture|whip|beat|starv|famish|Jew|Moor|black|negro|savage|slave|witch|devil|hell|damn|chastity|chaste|dishonou?r|honou?r|bed|naked|lust|wanton|harlot|strumpet|whore|ravish|seduc|incest|brothel|wine|drunk|mad|madness|wife-beat|obedien|tame|shrew|sword|fight|duel|war|battle|ghost|sin|crime"
RX = re.compile(r"\b(%s)\w*" % WORDS, re.I)
if __name__ == "__main__":
    pick = [int(a) for a in sys.argv[1:]]
    for n, t in enumerate(parse(), 1):
        if pick and n not in pick:
            continue
        for k, part in enumerate(split(n, t["paragraphs"]), 1):
            text = "\n\n".join(part).replace("\n", " ")
            hits = {}
            for m in RX.finditer(text):
                hits[m.group(1).lower()] = hits.get(m.group(1).lower(), 0) + 1
            print("== %d-%d %s: %s" % (n, k, t["caps"], ", ".join("%s %d" % kv for kv in sorted(hits.items(), key=lambda x: -x[1]))))
