// SPDX-License-Identifier: MIT
(() => {
  'use strict'
  const el = id => document.getElementById(id)
  const all = selector => Array.from(document.querySelectorAll(selector))
  const {labels: t, references, settings, profiles, home, lang, cityPages} =
    JSON.parse(el('evidence').textContent)
  const matrix = new Map(settings.map(row => [row.input_id + '/' + row.profile, row]))
  const byId = new Map(references.map(row => [row.case, row]))
  const chosen = el('pick')
  const filter = el('filter')
  const initial = 'FPX-025-B'
  const cell = (id, pref) => matrix.get(byId.get(id).input_id + '/' + pref)
  const label = profile => (profile.startsWith('civil') ? t.civil : t.solar) + ' · ' +
    (profile.endsWith('00') ? '00:00' : '23:00')
  const omitted = id => {
    const b = cell(id, 'solar_23')
    const z = cell(id, 'civil_23')
    return {...z, pillars: b.pillars, bazi_clock: b.bazi_clock, onset_status: b.onset_status, profile: 'omitted'}
  }
  function compare(id, pref) {
    const selected = cell(id, pref)
    const defaults = omitted(id)
    const pa = selected.pillars.split(' '), pb = defaults.pillars.split(' ')
    const changes = pa.map((item, i) => item !== pb[i])
    const bazi = changes.some(Boolean), ziwei = selected.ziwei_sha256 !== defaults.ziwei_sha256
    const kind = bazi ? (ziwei ? 'both' : 'bazi_only') : (ziwei ? 'ziwei_only' : 'same')
    return {selected, defaults, changes, ziwei, kind}
  }
  const ids = references.map(row => row.case)
  const groups = new Map(ids.map(id => [id, compare(id, byId.get(id).profile).kind]))
  let id = initial
  let pref = byId.get(id).profile
  let msgTimer
  function present(row, prefix, info) {
    const set = (name, value) => { el(prefix + name).textContent = value }
    const pillars = row.pillars.split(' ')
    pillars.forEach((name, i) => {
      set('p' + i, name)
      el(prefix + 'p' + i).parentElement.classList.toggle('hot', info.changes[i])
    })
    set('bazi', row.bazi_clock.replace('T', ' '))
    set('ziwei', row.ziwei_clock.replace('T', ' '))
    set('date', row.ziwei_date)
    set('life', row.life)
    set('body', row.body)
    set('cycle', row.onset_status === 'CALCULATED' ? t.available : t.missing)
    set('sha', row.ziwei_sha256)
    for (const [key, src] of Object.entries({date:'ziwei_date', life:'life', body:'body', cycle:'onset_status'})) {
      el(prefix + key).classList.toggle('highlight',info.selected[src] !== info.defaults[src])
    }
  }
  const off = offset => {
    const m = Math.round(Math.abs(offset) * 60)
    return (offset < 0 ? '-' : '+') + [Math.floor(m / 60), m % 60].map(n => String(n).padStart(2,'0')).join(':')
  }
  function transcript(server, row, zone) {
    const [year,month,day] = row.date.split('-').map(Number)
    const [hour,minute] = row.time.split(':').map(Number)
    const {date,time,latitude,longitude,offset,gender} = row
    const solar = pref.startsWith('solar'), midnight = pref.endsWith('00')
    const input = {date,time,latitude,longitude,offset,gender,solar,midnight}
    if (zone) input.timeZone = zone
    const requests = server === 'fatepal' ? [
      ['local_chart',{input,includeClocks:true,includeCycle:true}],
      ['local_ziwei_palaces',{input,language:'en'}]
    ] : [
      ['calculate_bazi_chart',{year,month,day,hour,minute,second:0,gender,longitude,timezone:offset,dstOffset:0,
        enableTrueSolarTime:solar,dayBoundaryMode:midnight?'MIDNIGHT_00':'ZI_HOUR_23'}],
      ['calculate_ziwei_chart',{datetime:date+'T'+time+':00'+off(offset),gender,longitude,
        clock:solar?'apparent-solar':'civil',leapMonth:'split-halves',dayBoundary:midnight?'midnight':'zi-23'}]
    ]
    return [
      {jsonrpc:'2.0',id:1,method:'initialize',params:{protocolVersion:'2025-11-25',capabilities:{},
        clientInfo:{name:'fatepal-clock-check',version:'1.1.0'}}},
      {jsonrpc:'2.0',method:'notifications/initialized'},
      ...requests.map(([name,args],i)=>({jsonrpc:'2.0',id:i+2,method:'tools/call',params:{name,arguments:args}}))
    ].map(x=>JSON.stringify(x)).join('\n')+'\n'
  }
  function code() {
    el('requests').textContent = transcript(el('server').value, cell(id, pref), byId.get(id).zone)
  }
  function linkState() {
    return id + (byId.get(id).profile === pref ? '' : '/' + pref)
  }
  function options() {
    const test = filter.value
    const filtered = ids.filter(k=>test==='all' || groups.get(k)===test || (test==='changed' && groups.get(k)!=='same'))
    chosen.replaceChildren(...filtered.map(k=>new Option(k,k)))
    if (!filtered.includes(id)) {
      id = filtered[0]
      pref = byId.get(id).profile
    }
    chosen.value = id
    el('count').textContent = filtered.length + ' / ' + ids.length
  }
  function status(value='') {
    el('status').textContent = value
    clearTimeout(msgTimer)
    if (value) msgTimer = setTimeout(()=>{ el('status').textContent='' },4400)
  }
  function render(write=true) {
    const ref = byId.get(id)
    const state = compare(id,pref)
    const {selected:r, defaults:d, changes, ziwei, kind} = state
    chosen.value = id
    el('current').textContent = id
    el('timestamp').textContent = r.date + ' · '+ r.time + '  UTC' + off(r.offset)
    el('details').textContent = [ref.zone, t[r.gender], t.latitude + ' ' + r.latitude + '°',
      t.longitude + ' ' + r.longitude + '°'].filter(Boolean).join('  /  ')
    el('utc').textContent = r.utc.replace('T',' ').replace('.000Z',' UTC')
    el('recorded').textContent = label(ref.profile)
    el('reset').disabled = ref.profile === pref
    el('chosenProfile').textContent = label(pref)
    el('statusKind').textContent = t[kind]
    el('diff').dataset.kind = kind
    const changed = t.heads.filter((v,i)=>changes[i])
    const pillarText = changed.length ? t.changeText + ' · '+ changed.join(' / ') + (lang==='en'?'.':'。') : t.matchHead
    el('result').textContent = pillarText + ' ' + (ziwei ? (r.life===d.life&&r.body===d.body?t.hidden:t.lifeChange) : t.noChange)
    el('missing').hidden = r.onset_status==='CALCULATED' && d.onset_status==='CALCULATED'
    present(r,'a',state)
    present(d,'b',state)
    all('button[data-option]').forEach(b=>{
      b.setAttribute('aria-pressed', String(pref.split('_').includes(b.dataset.option)))
    })
    all('[data-example]').forEach(b=>{
      b.setAttribute('aria-pressed', String(id===b.dataset.example && pref===ref.profile))
    })
    for (const p of profiles) {
      const row=cell(id,p), tr=el('row-'+p)
      tr.classList.toggle('selected', p===pref)
      tr.querySelector('button').setAttribute('aria-pressed', String(p===pref))
      const values=[row.pillars,row.bazi_clock.slice(11),row.ziwei_clock.slice(11),row.ziwei_date,row.life+' / '+row.body]
      values.forEach((v,i)=>{tr.cells[i+1].textContent=v})
    }
    el('source').textContent = id.startsWith('FPX-') ? t.tableLink : t.cityLink
    const chart = 'https://prcrecluse.github.io/fatepal/'
    const city = id.slice(0,id.lastIndexOf('-'))
    el('source').href = chart + (id.startsWith('FPX-') ?
      (lang==='en'?'':lang.toLowerCase()+'/')+'case-rows/#'+id : cityPages[city]+'local-tools/#region')
    el('key').textContent = r.input_id
    for (const a of all('a[data-language]')) a.href=a.dataset.language+'#'+linkState()
    el('copyUrl').value = home+'#'+linkState()
    el('copyUrl').hidden=true
    code()
    el('notice').textContent=''
    status()
    if (write) {
      const h = '#'+linkState()
      if (location.hash !== h) {
        try { history.replaceState(null,'',h) } catch (_) { location.hash=h }
      }
    }
  }
  function setCase(k,profile) {
    id=k
    pref=profile || byId.get(k).profile
    if (!Array.from(chosen.options).some(o=>o.value===id)) { filter.value='all'; options() }
    render()
  }
  function restore() {
    const hash=location.hash.slice(1)
    if (hash && document.getElementById(hash)) return
    const [value,profile,...other] = hash.split('/')
    const ok = byId.has(value) && (profile===undefined || profiles.includes(profile)) && !other.length
    id = ok ? value : initial
    pref = ok && profile || byId.get(id).profile
    filter.value='all'
    options()
    render(false)
    if(hash && !ok)status(t.wrong)
  }
  function save(filename,type,text) {
    const url=URL.createObjectURL(new Blob([text],{type}))
    const a=document.createElement('a')
    a.href=url; a.download=filename
    document.body.append(a); a.click(); a.remove()
    setTimeout(()=>URL.revokeObjectURL(url),15000)
  }
  async function copy(node,feedback) {
    const value=node.value ?? node.textContent
    let ok=false
    try {await navigator.clipboard.writeText(value); ok=true} catch (_) {}
    if ((node.value ?? node.textContent) !== value) return
    if (!ok) {
      if(node.hidden)node.hidden=false
      if (node.select) { node.focus();node.select() }
      else {
        const range=document.createRange()
        range.selectNodeContents(node)
        const selection=window.getSelection()
        selection.removeAllRanges()
        selection.addRange(range)
      }
    }
    feedback.textContent=ok?t.copied:t.manual
  }
  for(const node of all('[data-copy]'))node.addEventListener('click',()=>copy(el(node.dataset.copy),el(node.dataset.feedback)))
  const basename=()=>id+'-'+pref
  el('save-case').addEventListener('click',()=>{
    const {selected,defaults,kind}=compare(id,pref)
    const values=['pillars','bazi_clock','ziwei_clock','ziwei_date','life','body','onset_status','ziwei_sha256']
    const subset=Object.fromEntries(values.map(k=>[k,defaults[k]]))
    save('FatePal-'+basename()+'.json','application/json',JSON.stringify({
      edition:'1.1.0',synthetic:true,source:home+'#'+linkState(),reference:byId.get(id),
      selected,openfate_0_8_0_omissions:subset,change:kind,
      credit:el('credit').textContent,license:'https://creativecommons.org/licenses/by/4.0/'
    },null,2)+'\n')
  })
  el('save-log').addEventListener('click',()=>save(el('server').value+'-'+basename()+'.jsonl','application/x-ndjson',el('requests').textContent))
  el('server').addEventListener('change',()=>{code();el('notice').textContent=''})
  filter.addEventListener('change',()=>{options();render()})
  chosen.addEventListener('change',()=>setCase(chosen.value))
  for (const [action,inc] of [['prev',-1],['next',1]]) {
    el(action).addEventListener('click',()=>setCase(chosen.options[(chosen.selectedIndex+inc+chosen.options.length)%chosen.options.length].value))
  }
  el('reset').addEventListener('click',()=>setCase(id))
  for (const b of all('button[data-option]'))b.addEventListener('click',()=>{
    const group=pref.split('_')
    group[b.dataset.option.match(/^[0-9]/)?1:0]=b.dataset.option
    setCase(id, group.join('_'))
  })
  for(const tr of all('tr[data-profile]')) tr.addEventListener('click',()=>setCase(id,tr.dataset.profile))
  for(const b of all('[data-example]'))b.addEventListener('click',event=>{
    if (b.matches('a') && (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey)) return
    event.preventDefault()
    setCase(b.dataset.example)
    if(b.matches('a'))el('compare').scrollIntoView({block:'start'})
  })
  window.addEventListener('hashchange',restore)
  window.addEventListener('pageshow',()=>{if(!location.hash || !document.getElementById(location.hash.slice(1)))restore()})
  document.body.classList.add('ready')
  options()
  render(false)
  restore()
})()
