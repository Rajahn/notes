// 把 mdBook 生成的 print.html 打印成 PDF：A4、页眉书名、页脚页码、PDF 书签。
// 用法：node scripts/pdf.js INPUT_PRINT_HTML OUTPUT_PDF
// 需要 playwright（npm install playwright）及其 Chromium。
// 公式样式来自 KaTeX 的 CDN；没有网络时，可以把 KATEX_DIST 设为本地 katex/dist 目录。
const path = require('path');
const { pathToFileURL } = require('url');
const { chromium } = require('playwright');

async function main() {
  const [input, output] = process.argv.slice(2);
  if (!input || !output) {
    console.error('usage: node scripts/pdf.js INPUT_PRINT_HTML OUTPUT_PDF');
    process.exit(2);
  }
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    // print.html 加载后会调用 window.print()，这里改成空操作。
    await page.addInitScript(() => { window.print = () => {}; });
    if (process.env.KATEX_DIST) {
      const dist = path.resolve(process.env.KATEX_DIST);
      await page.route(/cdn\.jsdelivr\.net\/npm\/katex@[^/]+\/dist\//, (route) => {
        const rel = route.request().url().split('/dist/')[1];
        return route.fulfill({ path: path.join(dist, rel) });
      });
    }
    // 先等 load：大书的 print.html 要解析很久，只等 networkidle 可能在解析完之前就放行。
    await page.goto(pathToFileURL(path.resolve(input)).href, { waitUntil: 'load', timeout: 600000 });
    await page.waitForLoadState('networkidle', { timeout: 600000 });
    // 指向本书其他章节的相对链接在 PDF 里打不开，改成 PDF 内部跳转。print.html 按目录顺序拼接各章，
    // 章与章之间隔着一个分页的 div：侧栏里第 k 个章节链接对应正文里第 k 段，跳到这一段的第一个标题。
    const internal = await page.evaluate(() => {
      const main = document.querySelector('main');
      if (!main) return 0;
      const base = new URL('.', location.href);
      const locate = (href) => {
        if (/^[a-z][a-z0-9+.-]*:/i.test(href) || href.startsWith('#')) return null;
        const url = new URL(href, location.href);
        if (!url.pathname.startsWith(base.pathname)) return null;
        return { file: decodeURIComponent(url.pathname.slice(base.pathname.length)), id: decodeURIComponent(url.hash.slice(1)) };
      };
      const files = [...document.querySelectorAll('#sidebar ol.chapter a[href]')]
        .map((a) => locate(a.getAttribute('href')))
        .filter(Boolean)
        .map((t) => t.file);
      // 按文档顺序走一遍正文：遇到分页 div 就进入下一段，记下每段第一个带 id 的标题。
      const heads = [null];
      const walker = document.createTreeWalker(main, NodeFilter.SHOW_ELEMENT);
      for (let el = walker.nextNode(); el; el = walker.nextNode()) {
        if (el.tagName === 'DIV' && /break-before:\s*page/.test(el.getAttribute('style') || '')) {
          heads.push(null);
        } else if (heads[heads.length - 1] === null && /^H[1-6]$/.test(el.tagName) && el.id) {
          heads[heads.length - 1] = el.id;
        }
      }
      if (!files.length || heads.length !== files.length) return -1;
      const first = new Map(files.map((file, k) => [file, heads[k]]));
      let count = 0;
      for (const a of main.querySelectorAll('a[href]')) {
        const t = locate(a.getAttribute('href'));
        if (!t || !first.has(t.file)) continue;
        const id = t.id && document.getElementById(t.id) ? t.id : first.get(t.file);
        if (!id) continue;
        a.setAttribute('href', '#' + id);
        count += 1;
      }
      return count;
    });
    if (internal < 0) console.warn('pdf: 章节分隔和目录对不上，章节间链接保持原样');
    const title = await page.evaluate(() => {
      const name = document.title;
      const cover = document.createElement('section');
      cover.className = 'pdf-cover';
      cover.innerHTML =
        '<h1></h1><p class="pdf-cover-note"></p>';
      cover.querySelector('h1').textContent = name;
      cover.querySelector('.pdf-cover-note').textContent =
        '离线 PDF 版　·　生成于 ' + new Date().toISOString().slice(0, 10);
      const style = document.createElement('style');
      style.textContent = `
        .pdf-cover { break-after: page; min-height: 230mm; display: flex;
          flex-direction: column; justify-content: center; text-align: center; }
        .pdf-cover h1 { font-size: 26pt; line-height: 1.4; margin: 0 0 12mm; }
        .pdf-cover-note { color: #555; font-size: 11pt; }
        details > *:not(summary) { display: block; }
        pre { white-space: pre-wrap; word-break: break-all; }
      `;
      document.head.appendChild(style);
      const main = document.querySelector('main') || document.body;
      main.insertBefore(cover, main.firstChild);
      // 打印版展开全部折叠块（练习答案等）。
      document.querySelectorAll('details').forEach((d) => { d.open = true; });
      return name;
    });
    await page.evaluate(() => document.fonts.ready);
    const small = 'font-size:8pt;color:#777;width:100%;padding:0 15mm;font-family:sans-serif;';
    await page.pdf({
      path: output,
      format: 'A4',
      margin: { top: '20mm', bottom: '20mm', left: '18mm', right: '18mm' },
      printBackground: true,
      displayHeaderFooter: true,
      headerTemplate: `<div style="${small}text-align:right;"><span class="title"></span></div>`,
      footerTemplate: `<div style="${small}text-align:center;"><span class="pageNumber"></span> / <span class="totalPages"></span></div>`,
      outline: true,
      tagged: true,
    });
    console.log(`pdf: ${output} (${title}; 章节间链接 ${Math.max(internal, 0)} 条)`);
  } finally {
    await browser.close();
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
