/**
 * samecall.ai のお問い合わせフォーム（会社サイト・サービスサイト・PoCページ共通）の受け口。
 * 送信内容を、指定したスプレッドシートのシートに1行ずつ追加する。
 *
 * 初回だけ：エディタ上部の関数選択で「setup」を選んで ▶実行 → 権限を許可する
 * コードを変えたら：デプロイ → デプロイを管理 → 鉛筆 → 新バージョン → デプロイ（URL は変わらない）
 * 動作確認：ウェブアプリの URL の末尾に ?test=1 をつけて開くと、テスト行を1行書き込む
 */

// 書き込み先のスプレッドシート（URL の /d/ と /edit のあいだ）とシート（URL の gid=… の数字）
const SPREADSHEET_ID = '1PlWrF1lspUYcIkyd-3AgjyZfHU0gNp8eTYUlBdD5LTM';
const SHEET_GID = 192736698;

// 通知メールの宛先。空のままなら送らない（例: 'info@example.com'。複数はカンマ区切り）
const NOTIFY_TO = '';

const HEAD = ['受付日時', 'ご用件', '会社名', 'お名前', 'メールアドレス', '電話番号', 'お問い合わせ内容', '送信元'];
const KEYS = ['kind', 'company', 'name', 'email', 'tel', 'message', 'page'];
const MAX  = {kind: 50, company: 100, name: 60, email: 120, tel: 20, message: 2000, page: 200};

function doPost(e) {
  const p = (e && e.parameter) || {};
  if (p.website) return text_('ok');                   // ボット対策の隠し欄が埋まっていたら捨てる
  if (!p.email || !p.company) return text_('ok');      // 必須がない送信は捨てる
  try {
    save_(p);
  } catch (err) {
    console.error(err);                                // 「実行数」の画面で確認できる
  }
  return text_('ok');
}

function doGet(e) {
  if (e && e.parameter && e.parameter.test) {
    try {
      save_({kind: 'テスト', company: 'テスト送信', name: '-', email: 'test@example.com', tel: '', message: '動作確認', page: 'doGet test'});
      return text_('ok: テスト行を書き込みました / 通知メール: ' + (NOTIFY_TO ? NOTIFY_TO + ' に送信しました' : '宛先が空なので送っていません（NOTIFY_TO）'));
    } catch (err) {
      return text_('error: ' + err);
    }
  }
  return text_('ok');
}

// 初回にエディタから1回実行する（権限の許可と、見出し行の作成）
function setup() {
  const sh = sheet_();
  Logger.log('書き込み先: ' + sh.getParent().getName() + ' / ' + sh.getName());
}

function save_(p) {
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const sh = sheet_();
    const vals = KEYS.map(k => clean_(p[k], MAX[k]));
    sh.appendRow([new Date()].concat(vals));
    if (NOTIFY_TO) {
      const body = HEAD.slice(1).map((h, i) => h + '：' + vals[i]).join('\n');
      MailApp.sendEmail({
        to: NOTIFY_TO,
        subject: '【samecall.ai】' + vals[0] + '（' + vals[1] + '）',
        body: body + '\n\n' + sh.getParent().getUrl(),
        replyTo: vals[3]
      });
    }
  } finally {
    lock.releaseLock();
  }
}

function sheet_() {
  const ss = SpreadsheetApp.openById(SPREADSHEET_ID);
  const sh = ss.getSheets().find(s => s.getSheetId() === SHEET_GID) || ss.getSheets()[0];
  if (sh.getLastRow() === 0) {
    sh.appendRow(HEAD);
    sh.setFrozenRows(1);
  }
  return sh;
}

function clean_(v, n) {
  let s = String(v == null ? '' : v).slice(0, n);
  if (/^[=+\-@]/.test(s)) s = "'" + s;                 // 数式として実行されないようにする
  return s;
}

function text_(s) {
  return ContentService.createTextOutput(s);
}
