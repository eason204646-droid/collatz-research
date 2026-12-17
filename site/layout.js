import {groups} from './catalog.js'
import MarkdownIt from 'markdown-it'
const esc = new MarkdownIt().utils.escapeHtml

const repo = 'https://github.com/eason204646-droid/collatz-research'
const icons = {
  arrow:'M4 12h16m-6-6 6 6-6 6', out:'M6 18 18 6M6 6h12v12',
  book:'M12 6Q8 3 2 5v14q6-2 10 1 4-3 10-1V5q-6-2-10 1v14',
  lens:'M16 16l5 5M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0',
  moon:'M20.6 14a9 9 0 0 1-11-11A9 9 0 1 0 20.6 14Z',
  sun:'M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0',
  list:'M4 6h16M4 12h16M4 18h16'
}
const icon = key => `<svg class="icon ${key}" viewBox="0 0 24 24" aria-hidden="true"><path d="${icons[key]}"/></svg>`

export function layout(page, content, en) {
  const note = page?.file.startsWith('notes/')
  const base = note ? '../' : ''
  const home = base + (en?'en.html':'index.html')
  const title = en?'Collatz Research':'冰雹猜想研究'
  const lang = !page ? (en?'index.html':'en.html') : note ? '../en.html'
    : page.url.replace(/(\.en)?\.html$/,en?'.html':'.en.html')
  return `<!doctype html>
<html lang="${en?'en':'zh-CN'}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${page?esc(page.title)+' · ':''}${title}</title>
<link rel="icon" href="${base}mark.svg">
${page?' <link rel="stylesheet" href="'+base+'katex.min.css">':''}
<link rel="stylesheet" href="${base}reader.css">
<script src="${base}reader.js"></script>
</head><body>
<header><div class="bar wrap">
<a class="brand" href="${home}"><img src="${base}mark.svg" width="34" height="34" alt="">${en?'Collatz Research':'冰雹研究'}</a>
<nav><a href="${home}#library">${en?'Library':'手稿目录'}</a>
<a href="${base}README${en?'.en':''}.html">${en?'Overview':'研究概览'}</a>
<a href="${base}notes/verification.html">${en?'Verification':'复核指南'}</a></nav>
<div class="tools"><a href="${lang}" title="${note?'English library':en?'简体中文':'English'}">${en?'中文':note?'EN 目录':'English'}</a>
<button id="theme" aria-label="${en?'Toggle dark mode':'切换明暗模式'}">${icon('moon')}${icon('sun')}</button>
<a class="git" href="${repo}">GitHub ${icon('out')}</a></div>
</div><div id="progress"></div></header>
${content}
<footer class="wrap"><span>Collatz Research · <a href="${repo}/blob/main/LICENSE">MIT</a></span><a href="#top">${en?'Back to top':'回到顶部'} ↑</a></footer>
</body></html>`
}

function trajectory(start,en) {
  const series = [start]
  while (series.at(-1)!==1) {
    const n=series.at(-1)
    series.push(n%2 ? n*3+1 : n/2)
  }
  const last=series.length-1, peak=Math.max(...series)
  const x=i=>+(42+456*i/last).toFixed(2)
  const y=n=>+(220-46*Math.log10(n)).toFixed(2)
  const pts=series.map((n,i)=>x(i)+','+y(n)).join(' ')
  const px=x(series.indexOf(peak)), py=y(peak)
  return `<svg viewBox="0 0 515 250" role="img" aria-label="${en?'Starting value':'起点'} ${start} · ${last} ${en?'steps':'步'} · ${en?'peak':'峰值'} ${peak}">
  <defs><linearGradient id="wash${start}" x2="0" y2="1">
  <stop stop-color="currentColor" stop-opacity=".23"/><stop offset="1" stop-color="currentColor" stop-opacity=".02"/></linearGradient></defs>
  ${[1,10,100,1000,10000].map(n=>`<path d="M42 ${y(n)}H498" class="grid"/><text x="32" y="${y(n)+4}" text-anchor="end">${n}</text>`).join('')}
  ${[0,1,2,3,4,5].map(k=>Math.round(last*k/5)).map(i=>`<text x="${x(i)}" y="241" text-anchor="middle">${i}</text>`).join('')}
  <polygon points="42,220 ${pts} 498,220" fill="url(#wash${start})"/>
  <polyline points="${pts}" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>
  <circle cx="42" cy="${y(start)}" r="3.5"/><circle cx="498" cy="220" r="3.5"/>
  <circle cx="${px}" cy="${py}" r="5" class="peak"/><text x="${px}" y="${py-12}" class="label" text-anchor="middle">${peak}</text></svg>`
}

export function library(catalog,en) {
  const names = groups.map(g=>esc(g[+en]))
  const examples = [27,55,255]
  return `<main class="wrap">
<section class="hero"><div>
<div class="eyebrow"><i></i> ${en?'MATHEMATICAL NOTES':'COLLATZ RESEARCH'} <span>/</span> 3n + 1</div>
<h1>${en?'The Collatz conjecture':'冰雹猜想研究'}</h1>
<p>${en?'Halve even numbers. Triple odd numbers and add one. Does every positive integer eventually reach 1?':'从任意正整数出发，偶数除以 2，奇数乘 3 加 1。<br>反复迭代，是否总能到达 1？'}</p>
<a class="primary" href="README${en?'.en':''}.html">${icon('book')}${en?'Read the overview':'阅读研究概览'}</a>
<a class="more" href="notes/stages.html">${en?'Stage index':'阶段索引'} ${icon('arrow')}</a>
</div><figure>
<figcaption><span>${en?'Orbit · logarithmic scale':'原始轨道 · 对数纵轴'}</span>
<div class="choices"><em>n₀</em>${examples.map((n,i)=>`<button aria-pressed="${!i}">${n}</button>`).join('')}</div></figcaption>
${examples.map(n=>trajectory(n,en)).join('')}
</figure></section>
<section id="library"><div class="shelf"><h2>${en?'Manuscripts':'研究手稿'} <small id="count">${catalog.length}</small></h2>
<label class="search">${icon('lens')}<input type="search" placeholder="${en?'Search titles, stages, sections':'搜索标题、阶段或章节'}" aria-label="${en?'Search':'搜索手稿'}"><kbd>/</kbd></label></div>
${en?'<p>Manuscripts are in Chinese. The <a href="README.en.html">overview</a> and <a href="CONTRIBUTING.en.html">contribution guide</a> are also available in English.</p>':''}
<div class="columns"><aside class="filters">${[en?'All notes':'全部手稿',...names].map((n,i)=>
  `<button data-group="${i-1}" aria-pressed="${!i}">${n}<span>${i?catalog.filter(p=>p.group===i-1).length:catalog.length}</span></button>`).join('')}</aside>
<div class="papers">
${catalog.map(p=>`<div class="paper" data-group="${p.group}">
<a href="${p.url}"><span class="meta">${names[p.group]}${p.stage?'　/　'+(en?'Stage ':'阶段 ')+p.stage:''}</span>
<strong>${esc(p.title)}</strong><span class="time">${p.words} ${en?'min':'分钟'}</span>${icon('arrow')}</a>
<div class="matches" hidden>${p.sections.map(s=>`<a href="${p.url}#${esc(s.id)}">${esc(s.title)}</a>`).join('')}</div>
</div>`).join('')}
<p id="empty" hidden>${en?'No matching manuscripts. Try another topic or keyword.':'没有匹配的手稿，请换个关键词或研究方向。'}</p>
</div></div></section></main>`
}

export function reader(page,catalog,en) {
  const {file,position,sections} = page
  const note = position!==undefined
  const toc = sections.filter(s=>s.level==='h2' || s.level==='h3')
  const title = note?groups[page.group][0]:(en?'Collatz Research':'冰雹猜想研究')
  return `<main class="wrap reading">
<aside class="toc"><details open>
<summary>${icon('list')} ${en?'On this page':'本页目录'}</summary>
<div>${toc.map(s=>`<a class="${s.level}" href="#${esc(s.id)}">${esc(s.title)}</a>`).join('')}</div>
</details></aside>
<div class="sheet">
<div class="byline"><a href="${note?'../':''}${en?'en':'index'}.html#library">${en?'Library':'手稿目录'}</a> / ${title}
<a href="${repo}/blob/main/${file}">${en?'Source':'查看原稿'} ${icon('out')}</a></div>
<article>${page.body}</article>
${note?`<div class="next">${[position-1,position+1].map((i,j)=>catalog[i]?
  `<a href="../${catalog[i].url}"><small>${j?'下一篇 →':'← 上一篇'}</small>${esc(catalog[i].title)}</a>`:'<span></span>').join('')}</div>`:''}
</div></main>`
}
