"""Samecall 会社サイトのビルド。
python3 build.py  →  dist/ に公開用一式を作る。設定は config.json。"""
import html, json, os, re, shutil, sys

R = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(R, "config.json")))
BASE = "https://" + cfg["domain"]
E = html.escape
rd = lambda p: open(os.path.join(R, "src", p)).read()


def head_meta(title, desc, path):
    m = f'''<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{BASE}{path}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Samecall"><meta property="og:locale" content="ja_JP">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{BASE}{path}"><meta property="og:image" content="{BASE}/ogp.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#032D60">'''
    if cfg.get("cf_analytics_token"):
        m += f'''\n<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token":"{cfg["cf_analytics_token"]}"}}'></script>'''
    return m


# Rolebaton のロゴ（3色）
MARK = lambda w, cid="rbm": f'<svg width="{w}" height="{w}" viewBox="0 0 64 64" aria-hidden="true"><defs><clipPath id="{cid}"><rect x="4" y="17" width="38" height="20" rx="10"/></clipPath></defs><g transform="rotate(-30 32 32)"><rect x="4" y="17" width="38" height="20" rx="10" fill="#14213D"/><rect x="22" y="27" width="38" height="20" rx="10" fill="#1F5EFF"/><g clip-path="url(#{cid})"><rect x="22" y="27" width="38" height="20" rx="10" fill="#F0A030"/></g></g></svg>'
# Samecall の文字ロゴ（ll を2本のバトンに）
WM = '<svg class="wm" role="img" aria-label="Samecall" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 3020 584"><g transform="translate(0.000000,584.000000) scale(0.100000,-0.100000)" fill="currentColor"> <path d="M30035 5833 c-68 -12 -138 -26 -191 -39 -33 -8 -146 -32 -250 -53 -516 -108 -542 -115 -583 -179 l-24 -37 6 -805 c4 -443 10 -1649 13 -2680 7 -2102 0 -1922 80 -1964 38 -21 51 -21 528 -18 533 3 523 2 563 61 l23 34 0 2784 c0 2549 -1 2788 -16 2819 -26 55 -90 88 -149 77z M2380 5815 c-160 -13 -196 -17 -340 -41 -610 -101 -1072 -326 -1385 -674 -257 -285 -374 -610 -363 -1006 16 -575 315 -992 904 -1265 222 -103 644 -250 1018 -354 435 -121 766 -246 927 -350 269 -174 349 -476 191 -721 -300 -463 -1323 -439 -2057 49 -127 84 -216 159 -324 273 -110 116 -121 123 -181 124 -61 0 -66 -4 -317 -245 -484 -466 -463 -441 -444 -526 11 -50 12 -51 120 -163 228 -235 457 -402 756 -552 269 -135 388 -180 690 -259 404 -106 949 -128 1376 -56 741 125 1401 633 1614 1242 204 583 98 1175 -279 1567 -141 147 -374 299 -585 382 -30 11 -75 30 -100 42 -105 48 -331 118 -631 197 -468 122 -829 229 -937 277 -29 13 -79 36 -110 50 -476 214 -497 704 -43 952 198 108 552 156 865 117 491 -61 860 -207 1289 -511 100 -71 137 -52 297 156 68 89 158 207 201 261 42 55 97 124 122 154 114 133 89 187 -167 356 -390 260 -880 438 -1372 500 -277 35 -505 42 -735 24z M28190 5560 c-188 -42 -286 -63 -540 -115 -357 -75 -371 -81 -406 -162 -18 -41 -19 -458 -3 -968 6 -192 14 -1207 17 -2255 7 -1795 8 -1907 25 -1937 36 -66 29 -65 561 -65 520 -1 518 -1 560 55 l26 34 0 2668 0 2668 -26 35 c-49 63 -85 70 -214 42z M13390 4158 c-378 -32 -689 -174 -968 -442 l-115 -111 -25 35 c-51 70 -209 217 -293 273 -268 178 -483 240 -839 241 -329 1 -535 -54 -757 -201 -81 -53 -249 -197 -264 -225 -5 -10 -16 -18 -24 -18 -12 0 -15 20 -15 113 0 130 -18 185 -69 211 -51 27 -844 23 -888 -4 -68 -41 -63 120 -63 -1977 0 -1865 0 -1899 20 -1930 42 -69 37 -68 510 -64 467 3 474 4 510 63 20 33 20 47 20 1228 0 1279 0 1273 50 1430 70 220 232 390 438 461 360 124 708 -19 835 -343 64 -163 61 -88 67 -1483 5 -1209 6 -1272 23 -1299 37 -56 53 -58 504 -61 476 -4 476 -4 521 85 l22 44 0 1226 c0 1351 -3 1275 62 1440 207 528 990 595 1233 105 96 -195 95 -171 95 -1585 0 -1148 1 -1207 18 -1240 36 -68 39 -68 507 -72 465 -3 458 -4 502 61 l23 34 0 1251 c0 1501 -2 1541 -95 1821 -72 218 -161 361 -324 526 -247 248 -544 375 -956 409 -66 5 -129 9 -140 8 -11 0 -67 -5 -125 -10z M17150 4159 c-268 -22 -487 -82 -725 -199 -589 -288 -971 -828 -1082 -1525 -22 -139 -25 -525 -4 -660 74 -500 254 -879 566 -1190 111 -112 347 -295 379 -295 3 0 27 -13 53 -28 158 -91 422 -182 648 -221 157 -27 206 -31 398 -31 286 0 444 22 712 101 248 72 552 255 760 457 186 180 225 230 225 287 0 55 -11 68 -220 266 -102 97 -203 196 -224 220 -94 105 -137 99 -273 -38 -578 -577 -1496 -504 -1851 147 -72 131 -131 342 -101 361 8 5 607 9 1354 9 1442 0 1368 -2 1409 53 20 27 21 40 21 270 -1 257 -12 372 -64 627 -15 74 -97 309 -139 400 -310 671 -1029 1057 -1842 989z m329 -864 c326 -62 544 -233 658 -515 36 -89 57 -174 49 -195 -8 -23 -1764 -23 -1772 0 -8 20 30 143 72 234 155 337 600 550 993 476z M21310 4159 c-892 -75 -1584 -643 -1808 -1484 -16 -61 -35 -144 -41 -185 -6 -41 -16 -104 -21 -140 -15 -101 -12 -440 5 -560 44 -307 87 -452 213 -719 138 -294 407 -589 704 -772 179 -111 448 -216 638 -249 30 -5 96 -16 145 -24 139 -24 476 -21 630 4 467 78 822 282 1139 654 128 151 125 169 -78 370 -83 83 -193 195 -245 249 -143 150 -168 152 -288 20 -251 -276 -499 -398 -808 -396 -403 2 -744 235 -910 622 -258 605 -57 1362 431 1618 319 167 668 164 994 -9 143 -76 200 -122 353 -285 53 -57 90 -71 133 -51 16 7 151 137 300 288 246 249 272 279 278 316 11 61 -13 105 -101 191 -405 392 -1031 596 -1663 542z M6615 4135 c-11 -2 -67 -9 -125 -15 -368 -41 -800 -189 -1143 -392 -196 -116 -198 -135 -48 -361 55 -84 128 -196 162 -250 95 -151 106 -153 292 -61 256 129 424 178 770 224 215 28 505 -5 689 -80 240 -98 391 -289 400 -510 l3 -75 -625 0 c-767 -1 -822 -6 -1185 -126 -416 -137 -702 -397 -833 -759 -91 -248 -93 -528 -6 -788 231 -690 1166 -1091 2034 -870 169 42 352 134 524 262 71 52 133 93 138 90 4 -3 8 -65 8 -138 0 -148 13 -185 74 -215 48 -23 850 -16 891 7 70 41 66 -62 62 1407 -3 1430 0 1332 -56 1545 -113 425 -352 718 -740 909 -291 143 -530 191 -971 196 -162 2 -304 2 -315 0z m-474 -2217 c40 -29 142 -101 228 -161 406 -279 363 -237 359 -352 l-3 -88 -111 -76 c-176 -121 -300 -208 -438 -308 -73 -53 -139 -93 -152 -93 -26 0 -103 62 -128 102 -18 29 -22 112 -7 151 9 22 62 59 369 256 45 30 82 59 82 65 0 6 -76 60 -168 120 -92 60 -191 125 -220 144 -60 40 -72 61 -72 133 0 43 5 54 38 91 84 93 114 95 223 16z m1644 -773 c44 -43 33 -259 -14 -282 -9 -4 -215 -9 -459 -11 l-442 -3 -30 29 c-30 30 -30 32 -30 137 0 102 1 107 26 130 l27 25 449 0 449 0 24 -25z M24720 4129 c-387 -40 -755 -163 -1129 -376 -91 -53 -140 -87 -152 -108 -26 -41 -24 -102 4 -147 60 -98 288 -436 310 -460 42 -46 88 -39 226 31 491 250 1138 294 1506 103 101 -53 211 -165 258 -262 35 -72 73 -235 65 -278 -3 -16 -49 -17 -633 -17 -664 -1 -663 -1 -900 -50 -371 -76 -657 -241 -861 -494 -177 -221 -250 -431 -248 -726 1 -269 61 -457 223 -692 291 -424 922 -690 1492 -628 387 42 608 128 874 340 58 47 111 83 116 80 5 -4 9 -68 9 -143 0 -157 11 -193 70 -224 49 -26 811 -28 865 -2 70 33 66 -50 65 1293 -1 1447 -3 1489 -100 1766 -203 578 -704 923 -1445 995 -120 11 -497 11 -615 -1z m1092 -2196 c101 -100 118 -122 118 -149 0 -28 -45 -76 -437 -460 -709 -695 -708 -694 -732 -694 -22 0 -54 30 -537 495 -153 147 -153 140 -2 291 62 62 123 116 136 119 34 8 48 -3 234 -184 91 -89 170 -161 174 -161 5 0 203 194 439 430 375 375 434 430 460 430 25 0 50 -20 147 -117z"/> </g></svg>'
fonts = rd("fonts.html")
style = "<style>\n" + rd("base.css") + rd("theme.css") + rd("corp.css") + rd("palette.css") + rd("nav.css") + rd("refine.css") + rd("top.css") + "</style>"
# グローバルナビ（メガメニュー）。rolebaton-site の src/corp-nav.* と同じ内容
header = (rd("nav.html").replace("{{G}}", "").replace("{{MODS}}", " st").replace("{{WM}}", WM)
          + "\n" + rd("nav.js.html"))
footer = f'''<footer><div class="w">
  <div class="fg">
    <div><a class="logo" href="/" aria-label="Samecall トップ">{WM}</a><p class="ftag">判断が、人にもAIにも依存しない組織へ。</p></div>
    <div><h4>会社</h4><ul><li><a href="/#solution">ソリューション</a></li><li><a href="/company">会社概要</a></li><li><a href="/mission">ミッション・ビジョン</a></li><li><a href="/news">お知らせ</a></li><li><a href="/careers">採用</a></li></ul></div>
    <div><h4>ソリューション</h4><ul><li><a href="{E(cfg["service_url"])}/tsugu">tsugu（引き継ぎ書作成）</a></li><li><a href="{E(cfg["service_url"])}/samecall">Samecall（判断ナレッジ管理）</a></li></ul></div>
    <div><h4>お問い合わせ</h4><ul><li><a href="{E(cfg["service_url"])}/contact?type=doc">資料請求</a></li><li><a href="/contact">お問い合わせ</a></li><li><a href="/privacy">個人情報の取り扱い</a></li></ul></div>
  </div>
  <div class="fb"><small>© 2026 Samecall</small></div>
</div></footer>'''

SUB_CSS = """<style>
[hidden]{display:none!important}
.cpg{background:var(--pale);padding-block:clamp(48px,7vw,88px) clamp(72px,9vw,120px)}
.cpg .w{max-width:820px}
.cpg h1{font-size:clamp(1.7rem,3.2vw,2.3rem);margin-bottom:12px}
.cpg .lead{color:var(--muted);margin-bottom:28px;font-size:1rem;font-weight:400}
.card{background:var(--white);border-radius:24px;box-shadow:var(--sh);padding:clamp(24px,4vw,44px)}
.fm{display:grid;gap:22px}
.fm label,.fm legend{display:block;font-weight:700;color:var(--navy);font-size:.95rem;margin-bottom:8px}
.fm .rq{display:inline-block;margin-left:8px;padding:0 8px;border-radius:4px;background:var(--red);color:#fff;font-size:.7rem;line-height:1.7;vertical-align:2px}
.fm .op{display:inline-block;margin-left:8px;padding:0 8px;border-radius:4px;background:var(--line);color:var(--muted);font-size:.7rem;line-height:1.7;vertical-align:2px}
.fm input[type=text],.fm input[type=email],.fm input[type=tel],.fm textarea{width:100%;font:inherit;font-size:1rem;color:var(--ink);padding:12px 14px;border:1.5px solid #C9D3DF;border-radius:10px;background:#fff}
.fm textarea{min-height:160px;resize:vertical}
.fm input:focus,.fm textarea:focus{outline:none;border-color:var(--blue);box-shadow:0 0 0 3px rgba(1,118,211,.18)}
.fm fieldset{border:0;margin:0;padding:0}
.chs{display:flex;flex-wrap:wrap;gap:10px}
.chs label{margin:0;display:inline-flex;align-items:center;gap:8px;padding:10px 16px;border:1.5px solid #C9D3DF;border-radius:99px;font-weight:700;color:var(--ink);cursor:pointer;font-size:.92rem}
.chs input{accent-color:var(--blue);margin:0}
.chs label:has(input:checked){border-color:var(--blue);background:var(--sky);color:var(--blue2)}
.cf2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}
@media(max-width:640px){.cf2{grid-template-columns:minmax(0,1fr)}}
.agree{display:flex;gap:10px;align-items:flex-start;font-weight:400!important;color:var(--text)!important}
.agree input{margin-top:6px;accent-color:var(--blue)}
.fm .err{color:var(--red);font-size:.85rem;margin-top:6px}
.fm .btn{justify-self:center;min-width:240px}
.fm .btn[disabled]{opacity:.6;cursor:wait}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.done{text-align:center;display:grid;gap:12px;justify-items:center;padding:24px 0}
.done h2{font-size:1.5rem}
.msg{padding:14px 16px;border-radius:10px;background:#FDECEA;color:var(--red);font-size:.92rem}
.doc h2{font-size:1.15rem;margin:36px 0 8px}
.doc ol,.doc ul{padding-left:1.4em;margin:0}
.doc p{margin:0 0 8px}
.doc .date{color:var(--muted);font-size:.9rem}
</style>"""


def subpage(title, desc, path, body, noindex=False, script="", wide=False):
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{head_meta(title, desc, path)}
{'<meta name="robots" content="noindex">' if noindex else ''}
{fonts}
{style}
{SUB_CSS}
</head>
<body>
{header}
<main class="cpg{' wd' if wide else ''}"><div class="w">
{body}
</div></main>
{footer}
{script}
</body>
</html>
'''


CONTACT = '''<div class="pgh"><h1 class="hd2"><span>CONTACT</span>お問い合わせ</h1></div>
<div class="pg2">
<div class="pg-side">
  <p class="pg-cp">サービスのこと、取材や提携、採用のことなど、お気軽にご相談ください。</p>
  <p class="pg-tx">内容を確認のうえ、担当者よりメールでご連絡します。</p>
  <ul class="pg-ln">
    <li><a href="/service/contact?type=doc"><b>資料請求</b><small>サービス資料をお送りします</small><i></i></a></li>
    <li><a href="/service/tsugu"><b>急ぎの引き継ぎ</b><small>tsuguのご依頼はこちらから</small><i></i></a></li>
    <li><a href="/careers"><b>採用について</b><small>カジュアル面談を受け付けています</small><i></i></a></li>
  </ul>
</div>
<div class="card pg-fm">
<form class="fm" id="fm" novalidate>
  <fieldset><legend>ご用件<span class="rq">必須</span></legend>
    <div class="chs">
      <label><input type="radio" name="kind" value="サービスについて">サービスについて</label>
      <label><input type="radio" name="kind" value="取材・提携">取材・提携</label>
      <label><input type="radio" name="kind" value="採用">採用</label>
      <label><input type="radio" name="kind" value="その他">その他</label>
    </div>
  </fieldset>
  <div class="cf2">
    <div><label for="company">会社名<span class="rq">必須</span></label><input type="text" id="company" name="company" autocomplete="organization" maxlength="100" required></div>
    <div><label for="name">お名前<span class="rq">必須</span></label><input type="text" id="name" name="name" autocomplete="name" maxlength="60" required></div>
  </div>
  <div class="cf2">
    <div><label for="email">メールアドレス<span class="rq">必須</span></label><input type="email" id="email" name="email" autocomplete="email" maxlength="120" required></div>
    <div><label for="tel">電話番号<span class="op">任意</span></label><input type="tel" id="tel" name="tel" autocomplete="tel" maxlength="20"></div>
  </div>
  <div><label for="message">お問い合わせ内容<span class="op">任意</span></label><textarea id="message" name="message" maxlength="2000"></textarea></div>
  <div class="hp" aria-hidden="true"><label for="website">website</label><input type="text" id="website" name="website" tabindex="-1" autocomplete="off"></div>
  <label class="agree"><input type="checkbox" id="agree" required><span><a href="/privacy" target="_blank" rel="noopener">個人情報の取り扱い</a>に同意する</span></label>
  <div class="msg" id="msg" hidden></div>
  <button class="btn" type="submit" id="send">送信する</button>
</form>
<div class="done" id="done" hidden><h2>送信しました</h2><p>担当者よりメールでご連絡します。</p><a class="btn ol" href="/">トップへ戻る</a></div>
</div>
</div>'''

CONTACT_JS = '''<script>
(() => {
  const ENDPOINT = __EP__;
  const f = document.getElementById("fm"), msg = document.getElementById("msg"), btn = document.getElementById("send");
  const T = {service: "サービスについて", media: "取材・提携", recruit: "採用"};
  const t = T[new URLSearchParams(location.search).get("type")];
  if (t) f.querySelector(`input[value="${t}"]`).checked = true;
  const rq = f.querySelector('label[for=company] span');
  const sync = () => { const k = f.querySelector('input[name=kind]:checked'); const r = k && k.value === "採用";
    rq.textContent = r ? "任意" : "必須"; rq.className = r ? "op" : "rq"; };
  f.querySelectorAll('input[name=kind]').forEach(el => el.addEventListener("change", sync)); sync();
  const err = (el, text) => {
    const box = el.closest("fieldset,div,label"); let e = box.querySelector(".err");
    if (!text) { if (e) e.remove(); el.removeAttribute("aria-invalid"); return; }
    if (!e) { e = document.createElement("p"); e.className = "err"; box.appendChild(e); }
    e.textContent = text; el.setAttribute("aria-invalid", "true");
  };
  f.addEventListener("submit", async ev => {
    ev.preventDefault(); msg.hidden = true;
    const kind = f.querySelector('input[name=kind]:checked');
    const checks = [
      [f.querySelector('input[name=kind]'), kind ? "" : "ご用件を選んでください"],
      [f.company, (f.company.value.trim() || (kind && kind.value === "採用")) ? "" : "会社名を入力してください"],
      [f.name, f.name.value.trim() ? "" : "お名前を入力してください"],
      [f.email, /^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(f.email.value.trim()) ? "" : "メールアドレスを正しく入力してください"],
      [f.querySelector("#agree"), f.querySelector("#agree").checked ? "" : "同意が必要です"],
    ];
    checks.forEach(([el, m]) => err(el, m));
    const bad = checks.find(([, m]) => m);
    if (bad) { bad[0].focus(); return; }
    if (f.website.value) return;
    if (!ENDPOINT) { msg.textContent = "現在フォームを準備中です。しばらくしてから、もう一度お試しください。"; msg.hidden = false; return; }
    btn.disabled = true; btn.textContent = "送信中…";
    const data = new URLSearchParams({kind: kind.value, company: f.company.value.trim(), name: f.name.value.trim(),
      email: f.email.value.trim(), tel: f.tel.value.trim(), message: f.message.value.trim(), page: (location.hostname + " " + document.referrer).slice(0, 200)});
    try {
      await fetch(ENDPOINT, {method: "POST", mode: "no-cors", body: data});
      f.hidden = true; document.getElementById("done").hidden = false; scrollTo({top: 0});
    } catch (e) {
      msg.textContent = "送信できませんでした。通信環境をご確認のうえ、もう一度お試しください。"; msg.hidden = false;
      btn.disabled = false; btn.textContent = "送信する";
    }
  });
})();
</script>'''.replace("__EP__", json.dumps(cfg.get("form_endpoint", "")))

PRIVACY = f'''<div class="card doc">
<h1>個人情報の取り扱い</h1>
<p class="date">制定日：{E(cfg["privacy_date"])}</p>
<p>{E(cfg["company"])}（以下「当社」）は、本サイトでお預かりする個人情報を、次のとおり取り扱います。</p>
<h2>1. 取得する情報</h2>
<p>お問い合わせフォームで、会社名・お名前・メールアドレス・電話番号・ご用件・お問い合わせ内容をお預かりします。</p>
<h2>2. 利用目的</h2>
<ol><li>お問い合わせへの回答、資料の送付</li><li>サービスのご提案・お見積り・日程の調整</li><li>サービスの改善（個人を特定しない形での集計に限ります）</li></ol>
<p>上記の目的以外には利用しません。</p>
<h2>3. 第三者への提供</h2>
<p>法令にもとづく場合を除き、ご本人の同意なく第三者へ提供しません。</p>
<h2>4. 取り扱いの委託</h2>
<p>お問い合わせ内容の保管・通知と本サイトの運営のため、外部のクラウドサービス（Google、Cloudflare）を利用します。委託先は適切に選び、必要な監督を行います。</p>
<h2>5. アクセス解析</h2>
<p>本サイトでは、Cookieを使わないアクセス解析（Cloudflare Web Analytics）で、閲覧ページ数などを個人を特定しない形で集計しています。</p>
<h2>6. 安全管理</h2>
<p>お預かりした個人情報は、閲覧できる人を限定し、漏えい・紛失・改ざんを防ぐための措置を講じて管理します。</p>
<h2>7. 開示・訂正・削除のご請求</h2>
<p>ご本人からの開示・訂正・利用停止・削除のご請求には、ご本人であることを確認したうえで、法令に従い対応します。<a href="/contact">お問い合わせフォーム</a>からご連絡ください。</p>
<h2>8. サービスでお預かりするデータ</h2>
<p>サービスの提供にあたりお預かりする業務データは、ご契約時に合意する目的と範囲に従って取り扱います。本方針とは別に、契約書の定めが優先します。</p>
<h2>9. 事業者</h2>
<p>{E(cfg["company"])}　代表 {E(cfg["representative"])}</p>
<h2>10. 改定</h2>
<p>本方針は、必要に応じて改定することがあります。改定後の内容は本ページに掲載した時点から効力を持ちます。</p>
</div>'''

NEWS = json.load(open(os.path.join(R, "src", "news.json")))
fd = lambda d: d.replace("-", ".")
def news_items(items):
    out = []
    for n in items:
        t = E(n["title"])
        if n.get("url"):
            ext = ' target="_blank" rel="noopener"' if n["url"].startswith("http") else ""
            t = f'<a href="{E(n["url"])}"{ext}>{t}</a>'
        out.append(f'<li><time datetime="{E(n["date"])}">{fd(n["date"])}</time><span class="nc">{E(n["cat"])}</span><p>{t}</p></li>')
    return '<ul class="nl">' + "".join(out) + "</ul>"
NEWS_PAGE = f'''<h1>お知らせ</h1>
<p class="lead">Samecallからのお知らせです。</p>
<div class="card">{news_items(NEWS)}</div>'''
CAREERS = '''<div class="pgh"><h1 class="hd2"><span>RECRUIT</span>採用情報</h1></div>
<div class="pg-intro">
  <p class="pg-cp">属人化という負債のない組織を、<br>一緒につくる仲間を探しています。</p>
  <p>下記のポジションを募集しています。まずはカジュアル面談で、お互いのことをお話ししましょう。応募の前提はありません。</p>
  <div class="crb"><a class="btn dk" href="/contact?type=recruit">カジュアル面談を申し込む</a><a class="btn ol" href="/mission">ミッションを見る</a></div>
</div>
<dl class="pg-rows">
  <div><dt>募集中のポジション</dt><dd><ul class="pg-jobs">
    <li><a href="/careers/cpo">CPO（Chief Product Officer）</a><span>tsuguとSamecall、2つのプロダクトの方向性を決める責任者</span></li>
    <li><a href="/careers/fde">FDE（Forward Deployed Engineer）</a><span>顧客の現場に入り、導入と開発の両方を担うエンジニア</span></li>
    <li><a href="/careers/cos">Chief of Staff</a><span>代表の右腕として、事業と組織を横断して前に進める役割</span></li>
    <li><a href="/careers/security">セキュリティエンジニア</a><span>顧客のデータを預かる仕組みを、安全に設計・運用する役割</span></li>
  </ul></dd></div>
  <div><dt>いまのSamecall</dt><dd><p>2027年の設立に向けて準備中のスタートアップです。退職や異動で担当が替わるときに、前任者の頭の中まで後任へ渡す<a href="/service/tsugu">tsugu</a>と、人とAIの判断を一つの基準にそろえる<a href="/service/samecall">Samecall</a>を手がけています。</p></dd></div>
  <div><dt>求める人物像</dt><dd class="pg-val">__VALUES__<p class="pg-val-nt">専門性はあればなおよし。上記以外の職種でも、まずはお気軽にご相談ください。</p></dd></div>
</dl>
__APPLY__'''

VALUES = """<p><b>パッション</b>属人化という負債を組織からなくすことに、本気で向き合える方</p>
<p><b>AIファースト</b>いま使えるテクノロジーで何ができるかを常に試し、最適解を探し続けられる方</p>
<p><b>顧客第一</b>顧客の現場に足を運び、顧客の成果を何より優先できる方</p>"""
JOBS = {
  "cpo": ("CPO（Chief Product Officer）", "tsuguとSamecall、2つのプロダクトの方向性を決める責任者", "何をつくり、<br>何をつくらないかを決める。",
    "tsuguとSamecall、2つのプロダクトの方向性を決め、顧客の現場で確かめながら事業の柱に育てる責任者です。代表と二人三脚で、何をつくり、何をつくらないかを決めます。",
    ["顧客へのインタビューやPoCから課題を見つけ、仮説を立てて確かめる", "プロダクトの戦略とロードマップを描き、優先順位を決める", "判断台帳やAIのガードレールなど、主要な機能の要件とUXを設計する", "料金とパッケージを設計する", "FDE・エンジニアと連携して、開発を前に進める"],
    ["BtoB SaaSのプロダクトマネジメント経験", "生成AI・LLMを使ったプロダクトづくりの経験", "カスタマーサクセス・業務改善・ナレッジマネジメント領域の知見", "自分で手を動かしてプロトタイプをつくれること"]),
  "fde": ("FDE（Forward Deployed Engineer）", "顧客の現場に入り、導入と開発の両方を担うエンジニア", "顧客の現場で、<br>プロダクトを完成させる。",
    "顧客の現場に入り込み、tsuguの引き継ぎ書作成やSamecallのPoCを、エンジニアリングで成功させる役割です。顧客の業務とデータに一番近い場所で、導入と開発の両方を担います。",
    ["Slack・メール・CRM・GitHubなど、顧客のツールとのデータ連携と取り込みを実装する", "LLMを使った抽出・整理のロジックを調整し、精度を評価する", "PoCを設計・実行し、確認工数や食い違い件数で効果を測る", "現場で得た知見をプロダクトに戻し、共通の機能にする", "顧客の情報システム部門と、権限やセキュリティを調整する"],
    ["Python・TypeScriptなどでの開発経験", "LLMのAPIやRAGを使った開発経験", "Salesforce・Slack・Google Workspaceなど、SaaSとの連携開発の経験", "顧客と直接やりとりしながら導入を進めた経験"]),
  "cos": ("Chief of Staff", "代表の右腕として、事業と組織を横断して前に進める役割", "決めることを整理し、<br>会社を前に進める。",
    "代表の右腕として、事業・組織・資金まわりを横断して前に進める役割です。設立準備期の「決めること・やること」を整理し、会社として動ける状態をつくります。",
    ["経営課題を整理し、重要なプロジェクトを推進・管理する", "設立や資金調達に向けて、事業計画や資料をつくる", "営業・PoC案件の推進や、パートナーとの調整を担う", "採用やオンボーディングなど、組織づくりを進める", "社内の判断ルールやオペレーションを設計する（自社でSamecallを体現する）"],
    ["事業推進・PMO・経営企画の経験", "スタートアップの立ち上げや資金調達の経験", "BtoBの営業・事業開発の経験", "人事・採用の経験"]),
  "security": ("セキュリティエンジニア", "顧客のデータを預かる仕組みを、安全に設計・運用する役割", "顧客が安心して、<br>データを預けられる会社にする。",
    "tsuguもSamecallも、顧客のメール・チャット・CRMなど、社外に出せない情報を扱います。プロダクトと会社の両方のセキュリティを設計・運用し、顧客が安心してデータを預けられる状態をつくる役割です。",
    ["プロダクトの権限設計・データの暗号化・ログ管理など、セキュリティの設計と実装", "AIに渡すデータの範囲と保管のルールを決め、仕組みにする", "顧客のセキュリティチェックシートへの回答と、情報システム部門との調整", "社内の情報セキュリティ規程とアカウント・端末の管理", "ISMSやSOC 2など、第三者認証の取得に向けた準備"],
    ["クラウド（GCP・AWSなど）でのセキュリティ設計・運用の経験", "SaaSの権限設計や、監査ログの設計・運用の経験", "セキュリティチェックシートの対応や、ISMS・SOC 2の取得・運用の経験", "生成AI・LLMを使ったシステムのリスク評価の経験"]),
}
APPLY = '''<div class="pg-apply"><p>応募・ご相談は、こちらからお気軽にどうぞ。</p><a class="btn dk" href="/contact?type=recruit">応募する</a></div>'''
CAREERS = CAREERS.replace("__VALUES__", VALUES).replace("__APPLY__", APPLY)
def job_page(title, lead, catch, about, tasks, nice):
    li = lambda xs: "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
    return f'''<div class="pgh"><h1 class="hd2"><span>RECRUIT</span>{title}</h1></div>
<div class="pg-intro">
  <p class="pg-cp">{catch}</p>
  <p>{about}</p>
  <div class="crb"><a class="btn dk" href="/contact?type=recruit">カジュアル面談を申し込む</a><a class="btn ol" href="/careers">採用情報へ戻る</a></div>
</div>
<dl class="pg-rows">
  <div><dt>主な業務</dt><dd>{li(tasks)}</dd></div>
  <div><dt>求める人物像</dt><dd class="pg-val">{VALUES}</dd></div>
  <div><dt>あればなおよし</dt><dd>{li(nice)}</dd></div>
  <div><dt>雇用形態</dt><dd><p>面談のうえご相談します。設立前のため、業務委託・副業からの参画も歓迎します。</p></dd></div>
  <div><dt>勤務地</dt><dd><p>リモート中心（必要に応じて対面）</p></dd></div>
  <div><dt>選考の流れ</dt><dd><p>カジュアル面談 → 面接（2〜3回） → オファー</p></dd></div>
</dl>
{APPLY}'''
COMPANY_PAGE = f'''<div class="pgh"><h1 class="hd2"><span>COMPANY</span>会社概要</h1></div>
<dl class="co">
  <dt>会社名</dt><dd>{E(cfg["company"])}</dd>
  <dt>代表者</dt><dd>{E(cfg["representative"])}</dd>
  <dt>設立</dt><dd>2027年予定（創業準備中）</dd>
  <dt>事業内容</dt><dd>引き継ぎ書作成サービス「<a href="/service/tsugu">tsugu</a>」の開発・提供<br>判断ナレッジ管理「<a href="/service/samecall">Samecall</a>」の開発・提供</dd>
</dl>
<!-- 代表紹介：公開するときはこのコメントを外して中身を書く
<section class="pg-rep">
  <h2 class="pg-h2">代表紹介</h2>
  <div class="pg-rep-g">
    <img src="/rep.jpg" alt="" width="480" height="600">
    <div>
      <p class="pg-rep-n">代表 {E(cfg["representative"])}</p>
      <p>経歴・ひとこと</p>
    </div>
  </div>
</section>
-->'''
SUB_CSS = SUB_CSS.replace("</style>", """.nl{list-style:none;margin:0;padding:0}
.nl li{display:grid;grid-template-columns:7em 6em minmax(0,1fr);gap:8px 16px;align-items:baseline;padding:18px 0;border-bottom:1px solid var(--line)}
.nl li:first-child{padding-top:0}.nl li:last-child{border-bottom:0;padding-bottom:0}
.nl time{font:600 .9rem var(--fp);color:var(--muted)}
.nl .nc{justify-self:start;font-size:.75rem;font-weight:700;padding:2px 10px;border:1px solid var(--line);color:var(--text)}
.nl p{margin:0;color:var(--ink);font-weight:700}.nl a{color:var(--ink)}.nl a:hover{color:var(--blue)}
@media(max-width:560px){.nl li{grid-template-columns:auto minmax(0,1fr)}.nl p{grid-column:1/-1}}
.cr h2{font-size:1.2rem;margin:36px 0 10px}.cr h2:first-child{margin-top:0}
.cr p{margin:0 0 8px}.cr ul{margin:0;padding-left:1.3em;display:grid;gap:6px}
.cr a:not(.btn){color:var(--blue);font-weight:700}
.crb{display:flex;flex-wrap:wrap;gap:12px;margin-top:32px}
</style>""")

NOTFOUND = '''<div class="card done"><h1>ページが見つかりません</h1><p>URLが変更されたか、削除された可能性があります。</p><a class="btn" href="/">トップへ</a></div>'''

# ---------- トップ ----------
TOP = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{head_meta("Samecall｜属人化という負債を、組織から取り除く。", "Samecallは、判断を組織に残し、人もAIも迷わず動ける仕組みをつくります。引き継ぎ書作成サービス「tsugu」と判断ナレッジ管理「Samecall」を提供しています。", "/")}
{fonts}
{style}
</head>
<body>
{header}
<main>
{rd("top.html").replace("{{SERVICE_URL}}", E(cfg["service_url"])).replace("{{MARK}}", MARK(30)).replace("{{COMPANY}}", E(cfg["company"])).replace("{{REP}}", E(cfg["representative"])).replace("{{NEWS}}", news_items(NEWS[:3]))}
</main>
{footer}
{rd("theme.js.html")}</body>
</html>
'''

MISSION = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{head_meta("ミッション・ビジョン｜Samecall", "Samecallのミッションは、AIと人、人と人の、業務の境界を最適にすること。ビジョンは、事業で起きる判断を起点に、役割と責任をデザインすることです。", "/mission")}
{fonts}
{style}
</head>
<body>
{header}
<main>
{rd("mission.html")}
</main>
{footer}
{rd("theme.js.html")}</body>
</html>
'''

# ---------- 書き出し ----------
D = os.path.join(R, "dist")
shutil.rmtree(D, ignore_errors=True)
os.makedirs(D)
w = lambda name, text: open(os.path.join(D, name), "w").write(text)
w("index.html", TOP)
w("mission.html", MISSION)
w("contact.html", subpage("お問い合わせ｜Samecall", "Samecallへのお問い合わせはこちらから。", "/contact", CONTACT, script=CONTACT_JS, wide=True))
w("news.html", subpage("お知らせ｜Samecall", "Samecallからのお知らせ。", "/news", NEWS_PAGE))
w("careers.html", subpage("採用｜Samecall", "Samecallの採用情報。CPO・FDE・Chief of Staff・セキュリティエンジニアを募集しています。", "/careers", CAREERS, wide=True))
os.makedirs(os.path.join(D, "careers"), exist_ok=True)
for k, v in JOBS.items():
    w(f"careers/{k}.html", subpage(f"{v[0]}｜採用｜Samecall", f"Samecallの{v[0]}の募集。{v[1]}。", f"/careers/{k}", job_page(*v), wide=True))
w("company.html", subpage("会社概要｜Samecall", "Samecallの会社概要。", "/company", COMPANY_PAGE, wide=True))
w("privacy.html", subpage("個人情報の取り扱い｜Samecall", "Samecallの個人情報の取り扱いについて。", "/privacy", PRIVACY))
w("404.html", subpage("ページが見つかりません｜Samecall", "", "/404", NOTFOUND, noindex=True))
w("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
  + "".join(f"<url><loc>{BASE}{p}</loc></url>\n" for p in ["/", "/mission", "/company", "/news", "/careers", "/careers/cpo", "/careers/fde", "/careers/cos", "/careers/security", "/contact", "/privacy"]) + "</urlset>\n")
w("_headers", "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: DENY\n"
  "  Strict-Transport-Security: max-age=31536000\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n")
for f in os.listdir(os.path.join(R, "assets")):
    shutil.copy(os.path.join(R, "assets", f), D)
if "{{" in TOP:
    sys.exit("置き換え漏れ: " + re.findall(r"\{\{[A-Z0-9_]+\}\}", TOP)[0])
if not cfg.get("form_endpoint"):
    print("注意: config.json の form_endpoint が未設定です（フォームは送信できません）", file=sys.stderr)
print("built:", ", ".join(sorted(os.listdir(D))), file=sys.stderr)
