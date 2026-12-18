# 本文/*.md から、音声用の「読み上げ原稿」を作る。
# ・見出しを「第N話。タイトル。」に
# ・「漢字（よみ）」は読みだけ残す（神名の読み違いを防ぐ）
# ・場面転換（＊）は長めの間に
# ・読み間違えやすい語は READINGS で、ひらがな/カタカナに置き換える
import re, sys, glob, os

READINGS = {
    "二柱": "ふたはしら", "三柱": "みはしら", "五柱": "いつはしら", "一柱": "ひとはしら",
    "造化三神": "ぞうかさんしん", "産屋": "うぶや", "成りませる": "なりませる",
    "浮ける脂": "うけるあぶら", "軋んだ": "きしんだ", "亡骸": "なきがら", "愛しい": "いとしい",
}
DICT = [tuple(l.split("\t")) for l in open("音声/読み辞書.tsv", encoding="utf-8").read().splitlines() if "\t" in l]
KANJI_NUM = "〇一二三四五六七八九"

def num_ja(n):
    n = int(n)
    if n < 10: return KANJI_NUM[n]
    t, o = divmod(n, 10)
    return ("" if t == 1 else KANJI_NUM[t]) + "十" + ("" if o == 0 else KANJI_NUM[o])

def convert(md):
    out = []
    for line in md.splitlines():
        s = line.strip()
        m = re.match(r"^# 第(\d+)話「(.+)」", s)
        if m:
            title = re.sub(r"[^\s「」、。（）]+?（([ぁ-んァ-ヶー・]+)）", r"\1", m.group(2))
            for k, v in sorted(list(READINGS.items()) + DICT, key=lambda kv: -len(kv[0])):
                title = title.replace(k, v)
            title = re.sub(r"\s*[─―]\s*", "。", title)
            out.append(f"第{num_ja(m.group(1))}話。{title}。\n")
            continue
        if s.startswith("#") or s.startswith("---") or s.startswith("*──") or not s:
            continue
        if s == "＊":
            out.append("\n……\n")
            continue
        s = re.sub(r"\*(.+?)\*", r"\1", s)
        s = re.sub(r"[^\s「」、。（）]+?（([ぁ-んァ-ヶー・]+)）", r"\1", s)
        s = re.sub(r"(?<=[ぁ-んァ-ヶー])（[\u4e00-\u9fff々ぁ-ん]+）", "", s)
        for k, v in sorted(list(READINGS.items()) + DICT, key=lambda kv: -len(kv[0])):
            s = s.replace(k, v)
        out.append(s)
    return "\n".join(out).replace("──", "、") + "\n"

if __name__ == "__main__":
    for n in sys.argv[1:]:
        f = glob.glob(f"本文/第{int(n):02d}話*.md")[0]
        txt = convert(open(f, encoding="utf-8").read())
        dst = f"音声/読み上げ原稿/ep{int(n)}.txt"
        open(dst, "w", encoding="utf-8").write(txt)
        print(dst, len(txt))
