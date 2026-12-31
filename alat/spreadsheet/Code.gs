// Penerima data SPJ dari dashboard RDF Jakarta. Dipasang di Google Sheets lewat Ekstensi > Apps Script.
// Jangan disalin langsung dari file ini: pakai tombol "Salin Skrip" di Menu Admin > Pengaturan supaya KUNCI terisi.
const KUNCI = '__KUNCI__';
const NAMA_SHEET = 'SPJ Dashboard';
const BARIS_JUDUL = 3;
const KOLOM = 16; // A-O data, P = ID SPJ (tersembunyi) untuk mencari baris yang diedit atau dihapus
const FORMAT = ['d-mmm-yy', '@', '@', '@', '@', '@', '@', '@', 'h:mm', 'h:mm', '[h]:mm', '#,##0', '#,##0', '#,##0', '@', '@'];
const RATA = ['center', 'center', 'left', 'left', 'center', 'left', 'left', 'left', 'right', 'right', 'right', 'right', 'right', 'right', 'center', 'left'];

function doGet() {
  return ContentService.createTextOutput('Penerima data SPJ aktif.');
}

// Isi kiriman: { kunci, baris: [[id, nilai A-O]] }. Nilai null = SPJ dihapus.
function doPost(e) {
  let hasil;
  try {
    const isi = JSON.parse(e.postData.contents);
    if (isi.kunci !== KUNCI) throw new Error('kunci salah, salin ulang skrip dari dashboard');
    const kunci = LockService.getScriptLock();
    kunci.waitLock(30000);
    try {
      tulis(isi.baris || []);
      SpreadsheetApp.flush();
    } finally {
      kunci.releaseLock();
    }
    hasil = { ok: true };
  } catch (err) {
    hasil = { ok: false, pesan: String((err && err.message) || err) };
  }
  return ContentService.createTextOutput(JSON.stringify(hasil)).setMimeType(ContentService.MimeType.JSON);
}

function tulis(baris) {
  const sheet = siapkanSheet();
  if (!baris.length) return;
  const akhir = Math.max(BARIS_JUDUL, sheet.getLastRow());
  const lama = akhir > BARIS_JUDUL ? sheet.getRange(BARIS_JUDUL + 1, 1, akhir - BARIS_JUDUL, KOLOM).getValues() : [];
  const posisi = new Map();
  lama.forEach((r, i) => { if (r[KOLOM - 1]) posisi.set(String(r[KOLOM - 1]), i); });

  const baru = [], hapus = [];
  new Map(baris).forEach((nilai, id) => {
    const i = posisi.get(id);
    if (!nilai) {
      if (i !== undefined) hapus.push(BARIS_JUDUL + 1 + i);
      return;
    }
    // Teks yang diawali = atau + tidak boleh menjadi rumus.
    const isi = nilai.concat(id).map(v => typeof v === 'string' && /^[=+]/.test(v) ? ' ' + v : v);
    if (i === undefined) { baru.push(isi); return; }
    // Wilayah yang dikoreksi di spreadsheet dipertahankan; Shift juga, selama di dashboard masih kosong.
    [5, 6].forEach(k => { if (lama[i][k] !== '') isi[k] = lama[i][k]; });
    if (isi[1] === '') isi[1] = lama[i][1];
    sheet.getRange(BARIS_JUDUL + 1 + i, 1, 1, KOLOM).setValues([isi]);
  });

  if (baru.length) {
    const kurang = akhir + baru.length - sheet.getMaxRows();
    if (kurang > 0) sheet.insertRowsAfter(sheet.getMaxRows(), kurang);
    sheet.getRange(akhir + 1, 1, baru.length, KOLOM)
      .setNumberFormats(baru.map(() => FORMAT))
      .setHorizontalAlignments(baru.map(() => RATA))
      .setBorder(true, true, true, true, true, true)
      .setValues(baru);
  }
  hapus.sort((a, b) => b - a).forEach(n => sheet.deleteRow(n));
}

function siapkanSheet() {
  const buku = SpreadsheetApp.getActiveSpreadsheet();
  const ada = buku.getSheetByName(NAMA_SHEET);
  if (ada) return ada;

  const sheet = buku.insertSheet(NAMA_SHEET);
  const kosong = Array(KOLOM).fill('');
  const atas = kosong.slice(), tengah = kosong.slice();
  ['Tanggal', 'SHIFT TYPE', 'PRODUCT TYPE', 'POLICE NO.', 'DOOR NO.', 'DISTRICT', 'SUB-DISTRICT', 'ASAL TPS/TPS 3R (Sampah)\nTUJUAN (RDF/Residu)', 'DWELLING TIME (HH:MM)']
    .forEach((v, i) => { atas[i] = v; });
  atas[11] = 'WEIGHT (kg)';
  atas[14] = 'NB.';
  ['IN', 'OUT', 'DURATION', 'GROSS', 'TARE', 'NETTO'].forEach((v, i) => { tengah[8 + i] = v; });
  const bawah = ['Date', 'Shift', 'Jenis_Produk', 'Plat Kendaraan', 'No. Pintu', 'Wilayah Kota', 'Kecamatan', 'Nama TPS / TPS 3R',
    'Jam Masuk', 'Jam Keluar', 'Durasi', 'Berat Isi', 'Berat Kosong', 'Netto', 'Keterangan', 'ID SPJ'];
  sheet.getRange(1, 1, 3, KOLOM).setValues([atas, tengah, bawah])
    .setFontWeight('bold').setHorizontalAlignment('center').setVerticalAlignment('middle').setWrap(true)
    .setBorder(true, true, true, true, true, true);
  sheet.getRange(1, 1, 2, KOLOM).setBackground('#666666').setFontColor('#ffffff');
  sheet.getRange(2, 9, 1, 6).setBackground('#ffc000').setFontColor('#000000');
  sheet.getRange(3, 1, 1, KOLOM).setFontSize(8);
  [1, 2, 3, 4, 5, 6, 7, 8, 15].forEach(k => sheet.getRange(1, k, 2, 1).merge());
  sheet.getRange(1, 9, 1, 3).merge();
  sheet.getRange(1, 12, 1, 3).merge();
  [85, 90, 115, 115, 95, 170, 155, 210, 90, 90, 80, 90, 90, 120, 200].forEach((lebar, i) => sheet.setColumnWidth(i + 1, lebar));
  sheet.setFrozenRows(BARIS_JUDUL);

  const produk = sheet.getRange(BARIS_JUDUL + 1, 3, sheet.getMaxRows() - BARIS_JUDUL, 1);
  sheet.setConditionalFormatRules([
    SpreadsheetApp.newConditionalFormatRule().whenTextStartsWith('RESIDU').setBackground('#473822').setFontColor('#ffe5a0').setRanges([produk]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenTextStartsWith('RDF').setBackground('#11734b').setFontColor('#d4edbc').setRanges([produk]).build()
  ]);
  // ID ikut di dalam filter supaya tidak terpisah dari barisnya saat data diurutkan.
  sheet.getRange(BARIS_JUDUL, 1, sheet.getMaxRows() - BARIS_JUDUL + 1, KOLOM).createFilter();
  sheet.hideColumns(KOLOM);
  return sheet;
}
