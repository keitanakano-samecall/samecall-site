/**
 * samecall.ai のお問い合わせフォーム（会社サイト・サービスサイト・PoCページ共通）の受け口。
 * 送信内容を、このスクリプトが入っているスプレッドシートのシートに1行ずつ追加する。
 *
 * 使い方
 *   1. 対象のスプレッドシートを開き、拡張機能 → Apps Script に、このファイルの中身をそのまま貼る
 *   2. デプロイ → 新しいデプロイ → 種類「ウェブアプリ」
 *        次のユーザーとして実行：自分
 *        アクセスできるユーザー：全員
 *   3. 発行された URL（https://script.google.com/macros/s/…/exec）を、サイトの config.json の form_endpoint に入れる
 *   コードを変えたら「デプロイを管理 → 編集 → 新バージョン」で更新する（URL は変わらない）
 */

// 書き込み先のシート（URL の gid=… の数字）。見つからなければ先頭のシートに書く
const SHEET_GID = 192736698;

// 通知メールの宛先。空のままなら送らない（例: 'info@example.com'。複数はカンマ区切り）
const NOTIFY_TO = '';

const HEAD = ['受付日時', 'ご用件', '会社名', 'お名前', 'メールアドレス', '電話番号', 'お問い合わせ内容', '送信元'];
const KEYS = ['kind', 'company', 'name', 'email', 'tel', 'message', 'page'];
const MAX  = {kind: 50, company: 100, name: 60, email: 120, tel: 20, message: 2000, page: 200};

function doPost(e) {
  const p = (e && e.parameter) || {};
  if (p.website) return done_();                       // ボット対策の隠し欄が埋まっていたら捨てる
  if (!p.email || !p.company) return done_();          // 必須がない送信は捨てる

  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const ss = SpreadsheetApp.getActive();
    const sh = ss.getSheets().find(s => s.getSheetId() === SHEET_GID) || ss.getSheets()[0];
    if (sh.getLastRow() === 0) {
      sh.appendRow(HEAD);
      sh.setFrozenRows(1);
    }
    const vals = KEYS.map(k => clean_(p[k], MAX[k]));
    sh.appendRow([new Date()].concat(vals));

    if (NOTIFY_TO) {
      const body = HEAD.slice(1).map((h, i) => h + '：' + vals[i]).join('\n');
      MailApp.sendEmail({
        to: NOTIFY_TO,
        subject: '【samecall.ai】' + vals[0] + '（' + vals[1] + '）',
        body: body + '\n\n' + ss.getUrl(),
        replyTo: vals[3]
      });
    }
  } finally {
    lock.releaseLock();
  }
  return done_();
}

// 動作確認用：ブラウザで URL を開くと ok と出る
function doGet() { return done_(); }

function clean_(v, n) {
  let s = String(v == null ? '' : v).slice(0, n);
  if (/^[=+\-@]/.test(s)) s = "'" + s;                 // 数式として実行されないようにする
  return s;
}

function done_() {
  return ContentService.createTextOutput('ok');
}
