import fs from 'node:fs'
import path from 'node:path/posix'
import {fileURLToPath} from 'node:url'
import MarkdownIt from 'markdown-it'
import Slugger from 'github-slugger'
import katex from 'katex'
import {groups} from './catalog.js'
import {layout, library, reader} from './layout.js'

process.chdir(fileURLToPath(new URL('.', import.meta.url)))
const out = 'dist'
const root = '../'
const notes = fs.readdirSync(root + 'notes').filter(f => f.endsWith('.md'))
const pages = new Map()
const links = []
const md = new MarkdownIt({html:false})
const escape = md.utils.escapeHtml
let formulas = 0, displays = 0

// Shield TeX before Markdown can interpret underscores, backslashes, pipes or
// line breaks. Only ordinary text tokens can expand these generated markers.
function protect(source, page) {
  if (source.includes('\uE000')) throw Error(page.file + ': reserved marker')
  const parts = /^ {0,3}(`{3,}|~{3,})[^\n]*\n[\s\S]*?^ {0,3}\1[ \t]*$|`+[^`\n]*`+|\$\$([\s\S]*?)\$\$|\$([^$\n]+)\$/gm
  return source.replace(parts, (raw, fence, block, inline, offset) => {
    if (block === undefined && inline === undefined) return raw
    const displayMode = block !== undefined
    const tex = (block ?? inline).trim()
    try {
      const html = katex.renderToString(tex, {displayMode, throwOnError:true, strict:'ignore', trust:false})
      const id = page.math.push({tex, html, displayMode, used:0}) - 1
      formulas++
      if (displayMode) displays++
      return '\uE000' + id + '\uE001'
    } catch (error) {
      throw Error(page.file + ':' + source.slice(0, offset).split('\n').length + ' ' + error.message)
    }
  })
}

const marker = /\uE000(\d+)\uE001/g
md.renderer.rules.text = (tokens, i, options, page) => {
  const text = tokens[i].content
  if (text.includes('$')) throw Error(page.file + ': unmatched math delimiter near ' + text.slice(0,100))
  return escape(text).replace(marker, (_, id) => {
    const math = page.math[id]
    math.used++
    return math.displayMode ? '<span class="equation" tabindex="0">' + math.html + '</span>' : math.html
  })
}

const github = 'https://github.com/eason204646-droid/collatz-research/'
function resolveLink(file, href) {
  if (/^([a-z]+:|\/\/)/i.test(href)) return href
  const [relative, hash] = href.split('#')
  const target = relative ? path.join(path.dirname(file), decodeURIComponent(relative)) : file
  if (target.startsWith('../') || path.isAbsolute(target)) throw Error(file + ': ' + href)
  const suffix = hash ? '#' + hash : ''
  if (pages.has(target)) {
    links.push({file, target, anchor:decodeURIComponent(hash || '')})
    return (relative ? path.relative(path.dirname(file), pages.get(target).url) : '') + suffix
  }
  const info = fs.statSync(root + target, {throwIfNoEntry:false})
  if (!info) throw Error(file + ': missing ' + target)
  return github + (info.isDirectory() ? 'tree/' : 'blob/') + 'main/' + target + suffix
}

md.renderer.rules.link_open = (tokens, i, options, page, renderer) => {
  const t = tokens[i]
  t.attrSet('href',resolveLink(page.file,t.attrGet('href')))
  return renderer.renderToken(tokens,i,options)
}

function compile(page) {
  const source = fs.readFileSync(root + page.file,'utf8')
  const tokens = md.parse(protect(source,page), page)
  const slugger = new Slugger()
  for (let i=0; i<tokens.length; i++) {
    const t = tokens[i]
    if (t.type !== 'heading_open') continue
    const heading = tokens[i+1].children.map(c => c.content).join('')
    const title = heading.replace(marker, (_, id) => page.math[id].tex)
    const id = slugger.slug(title)
    t.attrSet('id',id)
    page.ids.add(id)
    if (t.tag === 'h1') page.title = title
    else page.sections.push({title,id,level:t.tag})
  }
  if (!page.title) throw Error(page.file + ': missing title')
  page.body = md.renderer.render(tokens,md.options,page)
  if (page.math.some(m => m.used !== 1) || page.body.includes('\uE000'))
    throw Error(page.file + ': missing or duplicated formula')
  page.words = Math.max(1, Math.ceil(source.replace(/\s/g,'').length / 350))
  delete page.math
}

for (const file of ['README.md','README.en.md','CONTRIBUTING.md','CONTRIBUTING.en.md',
                    ...notes.map(f => 'notes/'+f)]) {
  pages.set(file,{file, url:file.replace(/\.md$/,'.html'), sections:[], ids:new Set(), math:[]})
}
for (const page of pages.values()) compile(page)
for (const {file,target,anchor} of links) {
  if (anchor && !pages.get(target).ids.has(anchor)) throw Error(file + ' → ' + target + '#' + anchor)
}

const catalog = []
const remaining = new Set(notes)
function add(id, group, stage) {
  const page = pages.get('notes/'+id+'.md')
  if (!remaining.delete(id+'.md')) throw Error('Unknown or duplicate note: '+id)
  Object.assign(page, {group,stage,position:catalog.length})
  catalog.push(page)
}
groups.forEach((group,i) => {
  for (const [id,stage] of Object.entries(group[2])) add(id,i,stage)
})
if (remaining.size) {
  groups.push(['其他手稿','Other manuscripts',{}])
  for (const name of remaining) add(name.slice(0,-3),groups.length-1,'')
}

// Output contains only generated pages, site assets and local KaTeX resources.
fs.mkdirSync(out+'/notes',{recursive:true})
for (const name of ['reader.css','reader.js','mark.svg']) fs.copyFileSync(name,out+'/'+name)
for (const name of ['katex.min.css','fonts']) fs.cpSync('node_modules/katex/dist/'+name,out+'/'+name,{recursive:true})
fs.copyFileSync('node_modules/katex/LICENSE',out+'/KaTeX-LICENSE.txt')
function write(url, html) {
  fs.writeFileSync(out+'/'+url, html)
}
for (const page of pages.values()) {
  const en = page.file.endsWith('.en.md')
  write(page.url,layout(page,reader(page,catalog,en),en))
}
for (const en of [false,true]) {
  write(en?'en.html':'index.html',layout(null,library(catalog,en),en))
}
console.log(`${pages.size} documents, ${formulas} formulas (${displays} display), ${links.length} document links checked.`)
