const topics={
 'Artificial intelligence':/\b(ai|llms?|gpt[-\d.]*|openai|claude|chatgpt|gemini|anthropic|artificial intelligence)\b/i,
 'Space':/\b(spacecraft|spacex|nasa|lunar|moon|mars|satellites?|astronauts?|orbit)\b/i,
 'Energy':/\b(energy|electricity|oil|gas|solar|fuel|nuclear|batteries)\b/i,
 'Climate':/\b(climate|warming|emissions|heatwave|floods?|wildfires?|drought|storms?)\b/i,
 'Privacy':/\b(privacy|surveillance|tracking|personal data|user data)\b/i,
 'Cybersecurity':/\b(hackers?|security|breach|ransomware|malware|hacked|cyber\w*)\b/i,
 'Economy':/\b(tariffs?|inflation|jobs|economy|trade|interest rates|recession|unemployment|wages)\b/i,
 'Startups':/\b(founders?|startups?|raises|ventures?|seed funding|series [abc])\b/i,
 'Open source':/\b(open.source|linux|github|gitlab|opensource|rust|python)\b/i,
 'Health':/\b(health|vaccine|disease|clinical|drug|cancer|treatment|medical|virus)\b/i,
 'Robotics':/\b(robots?|robotics|humanoid|automation)\b/i,
 'Chips':/\b(chips?|nvidia|gpu[s]?|amd|intel|semiconductor)\b/i
}
const stop=new Set('A An The How Will Are Why What New Can No Do Show Ask HN US As Is For You In To Of Behind Who Has With From This It If Your More On At My These That Its We Which When AIs AI Now Have Into Some Two All One First After Out May Just About His And Meet Over By Their They Be Should Here Does There Open Source Where Most Get Up Way Not Years Than But Says Could Vs Best Like And So Big Using Man Time Want All Year Has Day World'.toLowerCase().split(' '))
export function trends(d){
 const groups=new Map()
 for(const x of d.items){
   if(x.group==='Issues'||x.t<d.updated-86400)continue
   const tags=new Set()
   for(const [name,re] of Object.entries(topics))if(re.test(x.title))tags.add(name)
   for(const m of x.title.matchAll(/\b[A-Z][a-zA-Z]{2,20}\b/g)){
     if(stop.has(m[0].toLowerCase())||!m.index||Object.values(topics).some(re=>re.test(m[0])))continue
     tags.add(m[0])
   }
   for(const tag of tags){
     if(!groups.has(tag))groups.set(tag,{tag,items:[],bins:Array(12).fill(0)})
     const g=groups.get(tag);g.items.push(x);g.bins[Math.min(11,Math.max(0,11-Math.floor((d.updated-x.t)/7200)))]++
   }
 }
 const results=[]
 for(const g of groups.values()){
   const sources=new Set(g.items.map(x=>x.source))
   if(g.items.length<2||!topics[g.tag]&&sources.size<2)continue
   g.n=sources.size
   g.now=g.bins.slice(-3).reduce((a,b)=>a+b,0)
   g.prev=g.bins.slice(-6,-3).reduce((a,b)=>a+b,0)
   g.score=g.items.length+2*g.now+g.n
   results.push(g)
 }
 return results.sort((a,b)=>b.score-a.score).slice(0,24)
}
const problems=[
 ['Slow tools & high resource use',/\b(slow\w*|performance|latency|lag\w*|memory leak|high cpu|freez\w*|timeout\w*|hangs?)\b/i,'Measure the slowest step and compare a smaller, faster workflow.'],
 ['Installation & upgrades',/\b(install\w*|upgrad\w*|updat\w*|version|release|dependency|dependencies|setup)\b/i,'Prototype a compatibility check with clear recovery steps.'],
 ['Sign-in & access',/\b(sign[ -]?in|login|auth\w*|permission\w*|access denied|log in|oauth)\b/i,'Check how users recover when a session or permission expires.'],
 ['Data portability & sync',/\b(sync\w*|export\w*|import\w*|backup\w*|migrat\w*|restore|data loss)\b/i,'Test a reversible transfer with a preview and a conflict report.'],
 ['Developer integrations',/\b(api|sdk|plugins?|integrat\w*|extensions?|mcp|webhooks?|connectors?)\b/i,'Identify the highest-friction integration and build a minimal connector.'],
 ['Accessibility & layout',/\b(layout|responsive|accessibility|a11y|keyboard|screen reader|scroll\w*|contrast|font|overflow|dark mode)\b/i,'Reproduce the interaction at small widths and with keyboard navigation.'],
 ['Automation gaps',/\b(automat\w*|manual\w*|batch|repetitive|workflow\w*|schedule\w*)\b/i,'Find one repeated manual step and measure time saved by automating it.'],
 ['Price & plan limits',/\b(pricing|expensive|subscription|quota|costs?|paywall|rate limit\w*|afford\w*)\b/i,'Check whether a local alternative can cut recurring usage costs.'],
 ['Reliability & recovery',/\b(crash\w*|broken|breaks|fails?|failure|errors?|stuck|does not work|cannot|unable|missing)\b/i,'Reproduce one failure, then test an actionable diagnostic and retry flow.']
]
export function pains(d){
 const items=d.items.filter(x=>x.group==='Issues'||x.source==='HN Ask'&&/how|help|alternativ|problem|struggl|frustrat|wish|need/i.test(x.title))
 return problems.map(([tag,re,idea])=>{
  const rows=items.filter(x=>re.test(x.title)).sort((a,b)=>b.comments-a.comments)
  return {tag,idea,items:rows,comments:rows.reduce((n,x)=>n+x.comments,0),projects:new Set(rows.map(x=>x.group==='Issues'?new URL(x.url).pathname.split('/').slice(1,3).join('/'):'Ask HN')).size}
 }).filter(g=>g.items.length).sort((a,b)=>b.items.length-a.items.length)
}

// Compact evidence references keep the snapshot small and bind scores to this exact feed.
export function rankedSnapshot(feed){
 const ids=new Map(feed.items.map((item,i)=>[item,i]))
 const compact=({items,...g})=>({...g,refs:items.map(x=>ids.get(x))})
 return {at:feed.updated,topics:trends(feed).map(compact),problems:pains(feed).map(compact)}
}
