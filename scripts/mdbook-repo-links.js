#!/usr/bin/env node
// mdBook 预处理器：指向书内非 Markdown 文件或目录的相对链接，在网页版和 PDF 里改成 GitHub 上的地址。
// 验算脚本、输出记录和目录因此都能直接在 GitHub 上查看；Markdown 源文件保持相对链接，在仓库里照常可点。
// 指向书内章节（.md）和图片的链接不动，交给 mdBook 处理。
// 配置（book.toml）：
//   [preprocessor.repo-links]
//   command = "node ../scripts/mdbook-repo-links.js"
//   repository = "https://github.com/OWNER/REPO"
//   ref = "main"
'use strict';
const fs = require('fs');
const path = require('path');

if (process.argv[2] === 'supports') process.exit(0);

const LINK = /\]\(([^()\s]+)((?:\s+"[^"]*")?)\)/g;
const KEEP = /\.(md|png|jpe?g|gif|svg|webp)$/i;

function findRepoRoot(start) {
  for (let dir = path.resolve(start); ; dir = path.dirname(dir)) {
    if (fs.existsSync(path.join(dir, '.git'))) return dir;
    if (path.dirname(dir) === dir) return null;
  }
}

function main(input) {
  const [ctx, book] = JSON.parse(input);
  const cfg = (ctx.config.preprocessor || {})['repo-links'] || {};
  const repository = String(cfg.repository || '').replace(/\/+$/, '');
  const ref = String(cfg.ref || 'main');
  const src = path.resolve(ctx.root, (ctx.config.book || {}).src || 'src');
  const top = findRepoRoot(ctx.root);
  if (!repository || !top) {
    console.error('repo-links: 缺少 repository 配置或找不到仓库根目录，链接保持不变');
    return JSON.stringify(book);
  }

  const target = (dest, dir) => {
    if (/^[a-z][a-z0-9+.-]*:/i.test(dest) || dest.startsWith('#') || dest.startsWith('/')) return null;
    const hash = dest.indexOf('#');
    const file = hash < 0 ? dest : dest.slice(0, hash);
    const frag = hash < 0 ? '' : dest.slice(hash);
    let abs;
    try {
      abs = path.resolve(dir, decodeURIComponent(file));
    } catch (e) {
      return null;
    }
    if (!fs.existsSync(abs)) return null;
    const isDir = fs.statSync(abs).isDirectory();
    const inBook = !path.relative(src, abs).startsWith('..');
    if (!isDir && inBook && KEEP.test(abs)) return null;
    const rel = path.relative(top, abs);
    if (rel.startsWith('..')) return null;
    const url = rel.split(path.sep).map(encodeURIComponent).join('/');
    return `${repository}/${isDir ? 'tree' : 'blob'}/${ref}/${url}${frag}`;
  };

  // 只改写代码之外的文字：围栏代码块和行内代码原样保留。
  const rewriteText = (text, dir) => text.replace(LINK, (all, dest, title) => {
    const url = target(dest, dir);
    return url ? `](${url}${title})` : all;
  });
  const rewriteLine = (line, dir) => {
    const run = (k) => {
      let e = k;
      while (line[e] === '`') e++;
      return e - k;
    };
    let out = '';
    let done = 0;
    let pos = 0;
    for (;;) {
      const open = line.indexOf('`', pos);
      if (open < 0) break;
      const len = run(open);
      let close = -1;
      for (let s = open + len; ;) {
        const c = line.indexOf('`', s);
        if (c < 0) break;
        const l = run(c);
        if (l === len) {
          close = c;
          break;
        }
        s = c + l;
      }
      if (close < 0) {
        pos = open + len;
        continue;
      }
      out += rewriteText(line.slice(done, open), dir) + line.slice(open, close + len);
      done = pos = close + len;
    }
    return out + rewriteText(line.slice(done), dir);
  };
  const rewrite = (content, dir) => {
    let fence = null;
    return content.split('\n').map((line) => {
      const m = /^\s*(`{3,}|~{3,})/.exec(line);
      if (fence) {
        if (m && m[1][0] === fence[0] && m[1].length >= fence.length) fence = null;
        return line;
      }
      if (m) {
        fence = m[1];
        return line;
      }
      return rewriteLine(line, dir);
    }).join('\n');
  };

  const walk = (items) => {
    for (const item of items || []) {
      if (!item || !item.Chapter) continue;
      const ch = item.Chapter;
      if (ch.source_path) ch.content = rewrite(ch.content, path.dirname(path.join(src, ch.source_path)));
      walk(ch.sub_items);
    }
  };
  walk(book.sections);
  return JSON.stringify(book);
}

let input = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', (chunk) => { input += chunk; });
process.stdin.on('end', () => {
  try {
    process.stdout.write(main(input));
  } catch (error) {
    console.error(error);
    process.exit(1);
  }
});
