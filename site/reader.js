const root = document.documentElement
try {
  root.dataset.mode = localStorage.getItem('collatz-mode') || 'light'
} catch {}

document.addEventListener('DOMContentLoaded', () => {
  document.querySelector('#theme').onclick = () => {
    root.dataset.mode = root.dataset.mode === 'dark' ? 'light' : 'dark'
    try { localStorage.setItem('collatz-mode', root.dataset.mode) } catch {}
  }
  if (document.querySelector('#library')) initLibrary()
  else initReading()
})

function initLibrary() {
  const choices = document.querySelectorAll('.choices button')
  choices.forEach((button,i) => button.onclick = () => {
    choices.forEach(b=>b.setAttribute('aria-pressed', b===button))
    document.querySelectorAll('figure > svg').forEach((svg,j) => {
      svg.style.display = i===j ? 'block' : 'none'
    })
  })

  const input = document.querySelector('input')
  const filters = document.querySelectorAll('.filters button')
  const papers = document.querySelectorAll('.paper')
  const params = new URLSearchParams(location.search)
  input.value = params.get('q') || ''
  let group = [...filters].find(b=>b.dataset.group===params.get('group'))?.dataset.group || '-1'
  function update() {
    const q = input.value.trim().toLowerCase()
    filters.forEach(b=>b.setAttribute('aria-pressed', b.dataset.group===group))
    let visible=0
    for (const paper of papers) {
      const matches = paper.querySelector('.matches')
      let count=0
      for (const link of matches.children) {
        link.hidden = !q || !link.textContent.toLowerCase().includes(q)
        if (!link.hidden) count++
      }
      matches.hidden = !count
      const heading = paper.querySelector('a').textContent.toLowerCase()
      paper.hidden = (group!=='-1' && paper.dataset.group!==group) ||
        (!count && !heading.includes(q))
      if (!paper.hidden) visible++
    }
    document.querySelector('#count').textContent = visible
    document.querySelector('#empty').hidden = !!visible
    const url = new URL(location.href)
    for (const [key,value] of [['group',group==='-1'?'':group],['q',input.value]]) {
      if(value) url.searchParams.set(key,value)
      else url.searchParams.delete(key)
    }
    history.replaceState(null,'',url)
  }
  const shelf=document.querySelector('#library')
  function align() {
    if(shelf.getBoundingClientRect().top<60) shelf.scrollIntoView()
  }
  filters.forEach(b=>b.onclick=()=>{group=b.dataset.group; update(); align()})
  input.oninput=()=>{update(); align()}
  document.addEventListener('keydown', e=>{
    if(e.key==='/' && !e.ctrlKey && !e.metaKey && !e.altKey && document.activeElement!==input) {
      e.preventDefault()
      shelf.scrollIntoView()
      input.focus({preventScroll:true})
    }
  })
  update()
}

function initReading() {
  const menu = document.querySelector('.toc details')
  const mobile = matchMedia('(max-width: 850px)')
  menu.open = !mobile.matches
  mobile.onchange = () => { menu.open = !mobile.matches }
  const links = [...menu.querySelectorAll('a')]
  const headings = links.map(a=>document.getElementById(decodeURIComponent(a.hash.slice(1))))
  menu.onclick = e=>{if(mobile.matches && e.target.closest('a')) menu.open=false}
  const progress = document.querySelector('#progress')
  let active
  function sync() {
    const ratio = scrollY / Math.max(1,root.scrollHeight-innerHeight)
    progress.style.transform = 'scaleX('+Math.min(1,ratio)+')'
    const index = headings.findLastIndex(h=>h.getBoundingClientRect().top<=145)
    const next = links[index]
    if (next===active) return
    active?.removeAttribute('aria-current')
    active=next
    if (active) {
      active.setAttribute('aria-current','location')
      const list=active.parentElement
      if (!mobile.matches && (active.offsetTop<list.scrollTop ||
          active.offsetTop+active.offsetHeight>list.scrollTop+list.clientHeight))
        list.scrollTop=active.offsetTop-list.clientHeight/3
    }
  }
  for (const table of document.querySelectorAll('article table')) {
    const wrap=document.createElement('div')
    wrap.className='table-scroll'
    table.replaceWith(wrap)
    wrap.append(table)
  }
  const en = root.lang==='en'
  for (const equation of document.querySelectorAll('.equation')) {
    const source = equation.querySelector('annotation')?.textContent
    if (!source) continue
    const frame = document.createElement('span')
    frame.className='math-frame'
    const button = document.createElement('button')
    const label = en?'Copy LaTeX':'复制 LaTeX'
    button.textContent = label
    button.setAttribute('aria-live','polite')
    button.onclick = async () => {
      try {
        await navigator.clipboard.writeText(source)
        button.textContent=en?'Copied':'已复制'
        setTimeout(()=>{button.textContent=label},1500)
      } catch {
        window.prompt(label,source)
      }
    }
    equation.replaceWith(frame)
    frame.append(equation,button)
  }
  addEventListener('scroll',sync,{passive:true})
  addEventListener('resize',sync)
  sync()
}
