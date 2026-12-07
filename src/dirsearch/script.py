"""Script handling for English, Traditional Chinese and Simplified Chinese.

Everything is folded to one comparable form before indexing and querying:
Unicode NFKC (full width to half width), lower case, and Traditional characters
mapped to Simplified. Traditional to Simplified is mostly many to one, so folding
in that direction loses little for search.

The built-in table covers the vocabulary of the sample data and common local
service words. It is deliberately small and readable. For production, install the
optional extra (`pip install .[opencc]`, Apache 2.0) and it is used automatically.
"""
from __future__ import annotations
import unicodedata

# Traditional -> Simplified, one pair per character. Characters that are the same
# in both scripts are not listed.
_PAIRS = (
    "醫医 師师 會会 計计 廳厅 裝装 車车 國国 語语 粵粤 話话 廣广 東东 灣湾 區区 門门 診诊 專专 業业 "
    "維维 電电 氣气 馬马 學学 補补 習习 稅税 務务 產产 經经 紀纪 開开 關关 兒儿 齒齿 鐘钟 點点 華华 "
    "興兴 龍龙 鳳凤 寶宝 順顺 豐丰 樂乐 麵面 雞鸡 飯饭 館馆 燒烧 臘腊 髮发 簽签 證证 險险 貸贷 運运 "
    "遷迁 鎖锁 針针 藥药 現现 週周 這这 個个 們们 說说 講讲 預预 約约 時时 間间 號号 碼码 線线 網网 "
    "頁页 臺台 處处 價价 錢钱 買买 賣卖 進进 選选 濟济 銀银 行行 戶户 際际 護护 園园 灘滩 聯联 盟盟 "
    "長长 喬乔 橋桥 嶺岭 陽阳 雲云 傳传 統统 藝艺 術术 體体 適适 優优 惠惠 質质 問问 題题 館馆 歡欢 "
    "迎迎 請请 給给 訂订 單单 稱称 職职 員员 隊队 報报 導导 務务 筆笔 試试 驗验 檢检 查查 測测 "
    "義义 齊齐 寫写 譯译 視视 聽听 讀读 書书 畫画 動动 機机 場场 電电 腦脑 軟软 硬硬 盤盘 線线 "
    "漢汉 淨净 潔洁 環环 境境 衛卫 浴浴 廚厨 櫃柜 窗窗 簾帘 燈灯 暖暖 風风 換换 漏漏 鋪铺 磚砖 "
    "牆墙 漆漆 鐵铁 鋼钢 鋁铝 車车 輛辆 輪轮 胎胎 擋挡 檔档 驗验 冷冷 凍冻 熱热 壓压 監监 獄狱 "
    "婦妇 嬰婴 孫孙 親亲 愛爱 費费 輕轻 鬆松 療疗 復复 健健 骨骨 傷伤 痛痛 腳脚 頭头 頸颈 背背 "
    "針针 灸灸 推推 拿拿 按按 摩摩 參参 茸茸 蔘参 漁渔 鮮鲜 蝦虾 魚鱼 點点 心心 茶茶 樓楼 層层 "
    "律律 師师 移移 民民 簽签 婚婚 離离 繼继 承承 遺遗 囑嘱 房房 屋屋 租租 售售 貸贷 款款 稅税 報报 "
    "會会 計计 簿簿 記记 帳账 賬账 審审 薪薪 資资 員员 營营 業业 執执 照照 註注 冊册 證证 書书"
)
_T2S = {}
for pair in _PAIRS.split():
    if len(pair) == 2 and pair[0] != pair[1]:
        _T2S[pair[0]] = pair[1]

try:  # optional, better coverage
    import opencc  # type: ignore
    _CC = opencc.OpenCC("t2s")
except Exception:  # pragma: no cover - optional dependency
    _CC = None


def to_simplified(text: str) -> str:
    """Map Traditional Chinese characters to Simplified. Other text is unchanged."""
    if _CC is not None:
        return _CC.convert(text)
    return "".join(_T2S.get(ch, ch) for ch in text)


def normalize(text: str) -> str:
    """Fold width, case and script so all three forms compare equal."""
    text = unicodedata.normalize("NFKC", text)
    return to_simplified(text).lower()


def is_cjk(ch: str) -> bool:
    o = ord(ch)
    return 0x4E00 <= o <= 0x9FFF or 0x3400 <= o <= 0x4DBF or 0xF900 <= o <= 0xFAFF


def detect_script(text: str) -> str:
    """Return 'hant', 'hans', 'en' or 'mixed' for a piece of text (used for replies)."""
    cjk = [c for c in text if is_cjk(c)]
    latin = [c for c in text if c.isascii() and c.isalpha()]
    if not cjk:
        return "en"
    trad = sum(1 for c in cjk if c in _T2S)
    simp = sum(1 for c in cjk if c in set(_T2S.values()))
    script = "hant" if trad > simp else "hans" if simp > trad else "hant" if trad else "hans"
    return "mixed" if len(latin) > len(cjk) else script
