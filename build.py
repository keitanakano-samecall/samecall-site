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
WM = '<span class="wm" role="img" aria-label="Samecall"><span aria-hidden="true">Sameca</span><i aria-hidden="true"></i><i aria-hidden="true"></i></span>'
fonts = rd("fonts.html")
style = "<style>\n" + rd("base.css") + rd("theme.css") + rd("corp.css") + rd("palette.css") + "</style>"
header = f'''<header class="hd" id="top"><div class="w">
  <a class="logo" href="/" aria-label="Samecall トップ">{WM}</a>
  <nav class="cnav" aria-label="メイン"><a href="/#mission">ミッション</a><a href="/#solution">ソリューション</a><a href="/#rolebaton">Rolebaton</a><a href="/#company">会社概要</a></nav>
  <div class="acts"><a class="btn sm" href="/contact">お問い合わせ</a></div>
</div></header>'''
footer = f'''<footer><div class="w">
  <div class="fg">
    <div><a class="logo" href="/" aria-label="Samecall トップ">{WM}</a></div>
    <div><h4>会社</h4><ul><li><a href="/#mission">ミッション</a></li><li><a href="/#rolebaton">Rolebaton</a></li><li><a href="/#company">会社概要</a></li></ul></div>
    <div><h4>サービス</h4><ul><li><a href="{E(cfg["service_url"])}">Rolebaton</a></li></ul></div>
    <div><h4>お問い合わせ</h4><ul><li><a href="/contact">お問い合わせ</a></li><li><a href="/privacy">個人情報の取り扱い</a></li></ul></div>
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


def subpage(title, desc, path, body, noindex=False, script=""):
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
<main class="cpg"><div class="w">
{body}
</div></main>
{footer}
{script}
</body>
</html>
'''


CONTACT = '''<h1>お問い合わせ</h1>
<p class="lead">内容を確認のうえ、担当者よりメールでご連絡します。</p>
<div class="card">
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
</div>'''

CONTACT_JS = '''<script>
(() => {
  const ENDPOINT = __EP__;
  const f = document.getElementById("fm"), msg = document.getElementById("msg"), btn = document.getElementById("send");
  const T = {service: "サービスについて", media: "取材・提携", recruit: "採用"};
  const t = T[new URLSearchParams(location.search).get("type")];
  if (t) f.querySelector(`input[value="${t}"]`).checked = true;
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
      [f.company, f.company.value.trim() ? "" : "会社名を入力してください"],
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

NOTFOUND = '''<div class="card done"><h1>ページが見つかりません</h1><p>URLが変更されたか、削除された可能性があります。</p><a class="btn" href="/">トップへ</a></div>'''

# ---------- トップ ----------
TOP = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{head_meta("Samecall｜誰が判断しても、同じ答えに。", "Samecallは、人とAIの共通の判断基準をリアルタイムで管理し、暗黙知の可視化と属人化の防止を実現します。", "/")}
{fonts}
{style}
</head>
<body>
{header}
<main>
{rd("top.html").replace("{{SERVICE_URL}}", E(cfg["service_url"])).replace("{{MARK}}", MARK(30)).replace("{{COMPANY}}", E(cfg["company"])).replace("{{REP}}", E(cfg["representative"]))}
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
w("contact.html", subpage("お問い合わせ｜Samecall", "Samecallへのお問い合わせはこちらから。", "/contact", CONTACT, script=CONTACT_JS))
w("privacy.html", subpage("個人情報の取り扱い｜Samecall", "Samecallの個人情報の取り扱いについて。", "/privacy", PRIVACY))
w("404.html", subpage("ページが見つかりません｜Samecall", "", "/404", NOTFOUND, noindex=True))
w("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
  + "".join(f"<url><loc>{BASE}{p}</loc></url>\n" for p in ["/", "/contact", "/privacy"]) + "</urlset>\n")
w("_headers", "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: DENY\n"
  "  Strict-Transport-Security: max-age=31536000\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n")
for f in os.listdir(os.path.join(R, "assets")):
    shutil.copy(os.path.join(R, "assets", f), D)
if "{{" in TOP:
    sys.exit("置き換え漏れ: " + re.findall(r"\{\{[A-Z0-9_]+\}\}", TOP)[0])
if not cfg.get("form_endpoint"):
    print("注意: config.json の form_endpoint が未設定です（フォームは送信できません）", file=sys.stderr)
print("built:", ", ".join(sorted(os.listdir(D))), file=sys.stderr)
