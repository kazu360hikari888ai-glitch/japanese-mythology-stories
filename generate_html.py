"""
全50話のHTMLページを一括生成するスクリプト。
各話の Markdown 本文を読み込み、episode HTML テンプレートに当てはめて出力する。
"""
import os
import re
import glob

# === 各話のメタデータ ===
episodes = [
    # (話数, タイトル, 部番号, 部名, 概要)
    (1, "混沌の卵", 1, "天地開闢篇", "坂の途中の岩を挟んで、最初の夫婦が「殺す」「生む」と言い交わす。そこへ至る道は、まだ何ひとつ形のなかった頃から始まる。"),
    (2, "神世七代", 1, "天地開闢篇", "独りで成っては隠れていく神々。最後に現れた男女神イザナギとイザナミに、漂う国を固めよという命が下る。"),
    (3, "天の浮橋", 1, "天地開闢篇", "天の浮橋から矛を下ろし、最初の島を生む。柱を回り、先に声をかけたのは女神のほうだった。"),
    (4, "ヒルコの涙", 1, "天地開闢篇", "最初の子は、骨のない子だった。父は自ら、その子を葦の舟に乗せて海へ流す。"),
    (5, "国生み ─ 八つの島", 1, "天地開闢篇", "やり直しの誓いのあと、二柱は島をひとつずつ生んでいく。夫が声を上げて笑った、ただ一度の日。"),
    (6, "火の神", 1, "天地開闢篇", "最後に生まれたのは、火の子だった。焼かれながら、母は「抱いてあげて」と言う。"),
    (7, "剣と涙", 1, "天地開闢篇", "父は火の子を斬った。伸ばされた小さな腕の焦げ跡だけが、岩に残る。"),
    (8, "黄泉の国", 1, "天地開闢篇", "妻を追って、死者の国へ。「私の姿を見ないで」という約束を、男は守れるのか。"),
    (9, "腐乱の女神", 1, "天地開闢篇", "櫛の灯りに照らされたのは、変わり果てた妻の姿。黄泉の坂を、悲鳴とともに逃げる。"),
    (10, "千引の岩 ─ 永遠の別離", 1, "天地開闢篇", "千引の岩を挟んで、千人と千五百。別れのあと、禊の水から三柱の尊い子が生まれる。第一部完。"),

    (11, "月の裁き", 2, "高天原篇", "夜を治める月の神は、正しさだけを信じていた。食の女神を斬ったその日、昼と夜が分かれる。"),
    (12, "嵐の神", 2, "高天原篇", "母に会いたいと泣き続ける弟が、姉の治める高天原へ向かう。大地が揺れ、姉は武装して待つ。"),
    (13, "誓約（うけい）", 2, "高天原篇", "剣と勾玉を噛みくだいて、心の清さを確かめ合う誓約。けれど「勝った」と叫んだ弟は止まらない。"),
    (14, "天の斑馬", 2, "高天原篇", "機織りの殿に落とされた斑馬。いちばん若い織女が「きれい、でしょう」と言い残して息絶える。"),
    (15, "天岩戸 ─ 太陽消失", 2, "高天原篇", "微笑み続けた太陽が、とうとう「疲れた」とつぶやいて、岩戸の奥に閉じこもる。"),
    (16, "神々の祭り", 2, "高天原篇", "闇の河原に八百万の神々が集まる。桶の上でウズメが踊り、神々は腹の底から笑う。"),
    (17, "覗く太陽", 2, "高天原篇", "外の笑い声に、太陽は岩戸を少しだけ開く。鏡に映った自分の顔を、太陽ははじめて見る。"),
    (18, "光の帰還", 2, "高天原篇", "そっと差し伸べられた手と、張られた注連縄。光が戻り、太陽ははじめて本当に笑う。"),
    (19, "泣く乙女", 2, "高天原篇", "追放された弟は、食の女神を斬った。出雲の川で出会ったのは、姉たちを失って泣く娘だった。"),
    (20, "八俣大蛇（ヤマタノオロチ）", 2, "高天原篇", "「怖えよ。でも怖いから戦わねえって言ったら、お前はどうなる」。八つの酒樽と、温かい雨。第二部完。"),

    (21, "須賀の宮 ─ 嵐神の贖罪", 3, "出雲篇", "大蛇の尾から出た剣を姉に送り、嵐の神は須賀に宮を建てる。この国で最初の歌が生まれる。"),
    (22, "因幡の白兎", 3, "出雲篇", "皮を剥がれた白い兎に、荷物持ちの末っ子だけが手を差し伸べる。「大丈夫だよ」。"),
    (23, "二度の死", 3, "出雲篇", "兄たちに二度殺され、母に二度救われる。末っ子は、木の股をくぐって地の底の国へ。"),
    (24, "蛇の室屋", 3, "出雲篇", "目が合った瞬間に結ばれた。蛇の部屋の戸の隙間から、比礼がそっと差しこまれる。"),
    (25, "野火の試練", 3, "出雲篇", "四方から野火が迫る。鼠が教えた穴の底で、オオナムチは声を上げて笑う。"),
    (26, "大脱走", 3, "出雲篇", "父の髪を垂木に結び、娘を背負って走る。黄泉の坂の下から、父は呪いではなく祝福を叫ぶ。"),
    (27, "大国主の帰還", 3, "出雲篇", "兄たちを殺さずに追い払い、母の焼けた手を包む。今度の荷物は、自分で選んだ荷物だった。"),
    (28, "国造りの仲間たち", 3, "出雲篇", "手のひらに乗る口の悪い神と、国を作る。「お前、本当に大丈夫なのか」。"),
    (29, "恋多き神", 3, "出雲篇", "よその国の姫に歌を詠んだ夫に、妻は正座して歌で返す。「汝を除て、夫は無し」。"),
    (30, "国譲りの序曲", 3, "出雲篇", "豊かな出雲を、高天原が欲しがる。返された矢、迷うアマテラス。稲佐の浜に雷の神が降りる。第三部完。"),

    (31, "国譲り", 4, "天孫降臨篇", "国を譲った夜、大国主ははじめて「大丈夫だよ」と言えなくなる。「ずっと、重かったんだ」。"),
    (32, "天孫ニニギ", 4, "天孫降臨篇", "「えっ」。それが天孫の第一声だった。祖母は孫に鏡を渡して言う。「間違えたら、鏡を見なさい」。"),
    (33, "猿田彦 ─ 道の守護者", 4, "天孫降臨篇", "天と地の分かれ道に立つ、光る大きな神。足を震わせながら、ウズメだけがひとりで歩み寄る。"),
    (34, "高千穂の降臨", 4, "天孫降臨篇", "高千穂に降りた天孫の最初のできごとは、くしゃみだった。ウズメは伊勢の浜で、ひとつの別れを知る。"),
    (35, "花の姫と岩の姫", 4, "天孫降臨篇", "花の姫を選び、岩の姫をひと目見て返した。その一瞬で、命は花のように短くなる。"),
    (36, "炎の産屋", 4, "天孫降臨篇", "一夜で身ごもった妻を、夫はひとことで疑った。燃える産屋の前で、天孫ははじめて自分の顔を見る。"),
    (37, "海幸彦と山幸彦", 4, "天孫降臨篇", "借りた釣り針を失くした弟。兄は背中を向けて言う。「俺には、あの針しかなかったんだよ」。"),
    (38, "海神の宮殿", 4, "天孫降臨篇", "海の底の宮で三年。ため息ひとつで、兄の背中を思い出す。海の神が教えたのは、兄を苦しめる方法だった。"),
    (39, "兄の屈服", 4, "天孫降臨篇", "潮に溺れた兄が頭を下げる。弟は膝をついて言う。「針のことを、聞かせてください」。"),
    (40, "産屋の秘密 ─ 鰐の姿", 4, "天孫降臨篇", "「見ないで」と言われて、夫は見てしまう。妻は海の道を閉ざし、歌だけが行き交う。第四部完。"),

    (41, "日向を発つ", 5, "神武東征篇", "「なに、どうにかなる」。膝を叩く兄と、空を見上げる末っ子。四人の兄弟が、東へ船を出す。"),
    (42, "十六年の航海", 5, "神武東征篇", "亀の背の釣り人、木の板に数を刻む兄、常世を眺める兄。十六年の旅の果てに、生駒の山が見える。"),
    (43, "孔舎衙坂の敗北", 5, "神武東征篇", "日に向かって戦ったのが過ちだった。兄の雄叫びのあと、末っ子は兄の口癖で膝を叩く。"),
    (44, "熊野の闇 ─ 毒気と八咫烏", 5, "神武東征篇", "嵐の海に、ふたりの兄が消える。毒気に倒れた末っ子を、天からの剣と黒い烏が導く。"),
    (45, "兄宇迦斯の罠", 5, "神武東征篇", "自分の仕掛けた罠に倒れた兄と、兄を裏切った弟。天皇は、生まれてはじめて誰かのために嘘をつく。"),
    (46, "長髄彦との再戦", 5, "神武東征篇", "背中に日を負って、ふたたびあの男と向き合う。もうひとりの天つ神の御子が、大和にいた。"),
    (47, "橿原の宮", 5, "神武東征篇", "盃を四つ並べて、兄たちに語りかける。翌朝、末っ子は最初の天皇になる。"),
    (48, "ヒメタタライスズ ─ 皇后の秘密", 5, "神武東征篇", "自分の名前が大嫌いな娘と、空を見上げる天皇。狭井河のほとりの葦の小屋で、ふたりは結ばれる。"),
    (49, "三輪山の影", 5, "神武東征篇", "天皇の死後、母は歌で子どもたちに危険を知らせる。手が震えた兄と、震えなかった末っ子。"),
    (50, "神代の終わり ─ 不完全さの中の美", 5, "神武東征篇", "夜ごとに通う名も知らぬ男。娘は顔を見ずに、一本の糸で神と結ばれる。神代の最後の物語。第五部完。"),
    (51, "神々の遺言 ─ 現代を生きるあなたへ", 5, "神武東征篇", "千人と千五百。その差の五百のことを、ずっと考えていた。物語の外にいる、あなたへ。"),
]

# 本文ファイルからHTMLの本文を読みこむためのマッピング
# (MDファイルの対応する話数の一覧)
def find_md_file(ep_num):
    """話数からMDファイルを探す"""
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "本文")
    # 個別ファイル
    patterns = [
        os.path.join(base, f"第{ep_num:02d}話_*.md"),
        os.path.join(base, f"第{ep_num}話_*.md"),
    ]
    for p in patterns:
        matches = glob.glob(p)
        if matches:
            return matches[0]
    # 複数話ファイル
    range_files = glob.glob(os.path.join(base, "第*話_第*話.md"))
    for f in range_files:
        fname = os.path.basename(f)
        m = re.search(r'第(\d+)話_第(\d+)話', fname)
        if m:
            start, end = int(m.group(1)), int(m.group(2))
            if start <= ep_num <= end:
                return f
    return None

def extract_episode_text_from_md(md_path, ep_num, ep_title):
    """MDファイルからエピソードのHTMLテキストを抽出"""
    if not md_path or not os.path.exists(md_path):
        return f'<p>（第{ep_num}話の本文は準備中です）</p>'

    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 複数話ファイルの場合、該当話のセクションを抽出
    fname = os.path.basename(md_path)
    if re.search(r'第\d+話_第\d+話', fname):
        # "# 第XX話" で始まる部分を探す
        pattern = rf'# 第{ep_num}話[「：\s]'
        match = re.search(pattern, content)
        if match:
            start = match.start()
            # 次の "# 第" を探す
            next_match = re.search(r'\n# 第\d+話[「：\s]', content[start+1:])
            if next_match:
                end = start + 1 + next_match.start()
                content = content[start:end]
            else:
                # 最後の "---" or "*──" を探す
                last_sep = content.rfind('\n---\n')
                # 次の部完結マーカーまで
                next_part = re.search(r'\n\*──第.*部', content[start+1:])
                if next_part:
                    content = content[start:start+1+next_part.start()]
                else:
                    content = content[start:]
        else:
            return f'<p>（第{ep_num}話の本文は準備中です）</p>'

    # MD → HTML変換（簡易）
    lines = content.split('\n')
    html_parts = []
    for line in lines:
        line = line.rstrip()
        # ヘッダーをスキップ
        if line.startswith('#') or line.startswith('---') or line.startswith('*──'):
            continue
        if not line:
            continue
        # シーンブレイク
        if line.strip() in ['＊', '　　　　　　　　＊']:
            html_parts.append('    <p class="scene-break">＊</p>')
            continue
        # セリフ（「」を含む行）
        if '「' in line and '」' in line and line.strip().startswith('「'):
            text = line.strip().lstrip('　')
            html_parts.append(f'    <p class="dialogue">{text}</p>')
            continue
        # 通常テキスト
        text = line.strip().lstrip('　')
        if text:
            # インライン Markdown: **太字**, *イタリック*
            text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
            text = re.sub(r'(?<!\*)\*([^\*]+?)\*(?!\*)', r'<em>\1</em>', text)
            html_parts.append(f'    <p>{text}</p>')

    return '\n\n'.join(html_parts)


def generate_episode_html(ep_num, title, part_num, part_name, description):
    """エピソードHTMLを生成"""



    # 次話予告
    if ep_num < 51:
        next_ep = episodes[ep_num]
        part_num_next = next_ep[2]
        teaser = f'''
    <section class="next-episode-teaser" id="part{part_num_next}">
      <p class="next-episode-teaser__label">次回予告</p>
      <div class="episodes__grid next-teaser-grid">
        <a href="episode{ep_num+1}.html" class="episode-card episode-card--ep{ep_num+1}">
          <div class="episode-card__visual"><span class="episode-card__number">第 {ep_num+1} 話</span></div>
          <div class="episode-card__body">
            <h3 class="episode-card__title">{next_ep[1]}</h3>
            <p class="episode-card__synopsis">{next_ep[4]}</p>
            <span class="episode-card__cta">読む →</span>
          </div>
        </a>
      </div>
    </section>'''
    else:
        teaser = '''
    <section class="next-episode-teaser">
      <p class="next-episode-teaser__label">── 完 ──</p>
      <div class="episodes__grid next-teaser-grid">
        <div class="episode-card episode-card--final">
          <div class="episode-card__body" style="text-align: center;">
            <h3 class="episode-card__title">全51話 完結</h3>
            <p class="episode-card__synopsis">不完全な神々が紡いだ物語は、ここに幕を閉じる。しかし神々は消えたのではない──この国の隅々に息づいている。</p>
            <a href="index.html" class="episode-card__cta" style="justify-content: center; margin-top: 1.5rem;">目次へ戻る →</a>
          </div>
        </div>
      </div>
    </section>'''

    # 本文の取得
    md_path = find_md_file(ep_num)
    prose_content = extract_episode_text_from_md(md_path, ep_num, title)

    # 読了時間の推計（1分あたり約500文字）
    text_only = re.sub(r'<[^>]+>', '', prose_content)
    char_count = len(text_only)
    read_time = max(1, char_count // 500)

    img_src = f"images/ep{ep_num}.png"
    if not os.path.exists(os.path.join(output_dir, img_src)):
        img_src = f"images/part{part_num}.png"
    episode_img = f'\n  <div class="episode-top-image">\n    <img src="{img_src}" alt="第{ep_num}話 画像">\n  </div>'

    # 音声プレーヤー（website/audio/epN.mp3 があるときだけ）
    audio_html = ""
    if os.path.exists(os.path.join(output_dir, f"audio/ep{ep_num}.mp3")):
        next_url = f"episode{ep_num + 1}.html" if ep_num < 51 else ""
        next_link = f'<a href="{next_url}#listen">第{ep_num + 1}話へ進む →</a>' if next_url else "最後までお聴きいただき、ありがとうございました。"
        audio_html = f'''
  <div id="audioAnchor"></div>
  <section class="audio-player" id="audioPlayer" data-ep="{ep_num}" data-next="{next_url}" data-title="第{ep_num}話「{title}」" data-art="{img_src}" aria-label="音声で聴く">
    <div class="ap__head">音声で聴く <small>語り：AI朗読</small></div>
    <audio preload="metadata" src="audio/ep{ep_num}.mp3"></audio>
    <div class="ap__row">
      <button class="ap__skip ap__back" type="button" aria-label="15秒戻る">↺15</button>
      <button class="ap__play" type="button" aria-label="再生"><svg class="i-play" viewBox="0 0 24 24"><path d="M7 4.5v15l13-7.5z"/></svg><svg class="i-pause" viewBox="0 0 24 24"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg></button>
      <button class="ap__skip ap__fwd" type="button" aria-label="30秒進む">30↻</button>
      <div class="ap__track">
        <div class="ap__bar" tabindex="0" role="slider" aria-label="再生位置"><div class="ap__fill"></div></div>
        <div class="ap__time"><span class="ap__cur">0:00</span><span class="ap__dur">--:--</span></div>
      </div>
    </div>
    <div class="ap__speeds">速さ
      <button class="ap__speed" type="button" data-rate="0.9">0.9</button>
      <button class="ap__speed" type="button" data-rate="1">1.0</button>
      <button class="ap__speed" type="button" data-rate="1.2">1.2</button>
      <button class="ap__speed" type="button" data-rate="1.5">1.5</button>
    </div>
    <p class="ap__next">{next_link}</p>
  </section>'''

    # シェアボタンのURLエンコード
    import urllib.parse
    share_text = f"第{ep_num}話「{title}」─ 不完全な神々 ～日本神話物語～"
    encoded_share_text = urllib.parse.quote(share_text)
    share_url = f"https://twitter.com/intent/tweet?text={encoded_share_text}&hashtags=不完全な神々,日本神話"


    html = f'''<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>第{ep_num}話「{title}」─ 不完全な神々 ～日本神話物語～</title>
  <meta name="description" content="{description}">

  <!-- Open Graph / Twitter Card -->
  <meta property="og:type" content="article">
  <meta property="og:title" content="第{ep_num}話「{title}」─ 不完全な神々">
  <meta property="og:description" content="{description}">
  <meta property="og:image" content="images/ep{ep_num}.png">
  <meta name="twitter:card" content="summary_large_image">

  <!-- Structured Data -->
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "Article",
    "headline": "第{ep_num}話「{title}」",
    "description": "{description}",
    "isPartOf": {{
      "@type": "CreativeWorkSeries",
      "name": "不完全な神々 ～日本神話物語～"
    }},
    "position": {ep_num}
  }}
  </script>

  <!-- Google Fonts (non-blocking) -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+JP:wght@300;400;500;600;700;900&family=Shippori+Mincho:wght@400;500;600;700;800&display=swap">

  <link rel="stylesheet" href="style.css?v=22">
  <link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2280%22>⛩️</text></svg>">
</head>
<body>

  <header class="reading-header" id="readingHeader">
    <div class="reading-header__inner">
      <a href="index.html" class="reading-header__back">← 目次へ</a>
      <span class="reading-header__title">第{ep_num}話「{title}」</span>
      <div class="reading-font-controls">
        <button class="font-size-btn" data-size="small">小</button>
        <button class="font-size-btn" data-size="medium">中</button>
        <button class="font-size-btn" data-size="large">大</button>
        <button class="theme-toggle" id="themeToggle" aria-label="テーマ切り替え" style="margin-left: var(--space-md);">
          <span class="theme-toggle__icon">🌞</span>
        </button>
      </div>
    </div>
    <div class="reading-header__progress" id="progressBar"></div>
  </header>

  <div class="episode-hero">
    <p class="episode-hero__part">第{part_num}部「{part_name}」</p>
    <p class="episode-hero__number">第 {ep_num} 話</p>
    <h1 class="episode-hero__title">{title}</h1>
    <p class="reading-time">読了目安：約{read_time}分</p>
  </div>
{audio_html}
{episode_img}

  <article class="prose" id="proseContent">

{prose_content}

    <div class="episode-share reveal">
      <p class="episode-share__label">このエピソードをシェアする</p>
      <a href="{share_url}" target="_blank" rel="noopener noreferrer" class="share-btn share-btn--twitter">𝕏 (Twitter) でシェア</a>
    </div>

  </article>

{teaser}

  <footer class="site-footer">
    <p>不完全な神々 ～日本神話物語～</p>
    <p class="site-footer__copy">&copy; 2025-2026 All rights reserved.</p>
  </footer>

  <script src="reader.js" defer></script>
  <script src="audio.js?v=3" defer></script>

</body>
</html>'''

    return html


# === メイン処理 ===
output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "website")

for ep in episodes:
    ep_num, title, part_num, part_name, desc = ep
    # EP 1-3 は既存なのでスキップ（上書きする場合はコメントアウト）
    # if ep_num <= 3:
    #     continue
    html_content = generate_episode_html(ep_num, title, part_num, part_name, desc)
    filepath = os.path.join(output_dir, f"episode{ep_num}.html")
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f"✅ episode{ep_num}.html 生成完了")

print("\n🎉 全HTMLページ生成完了！")
