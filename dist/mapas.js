(()=>{
 const d=window.MARAJO_CAR,b=window.BOLETIM_MARAJO,s=window.MARAJO_SIGEF;
 const at=id=>document.getElementById(id), n=v=>v.toLocaleString('pt-BR');
 const el=(tag,a={})=>{const k=document.createElementNS('http://www.w3.org/2000/svg',tag); for(const [x,v] of Object.entries(a))k.setAttribute(x,String(v));return k;};
 const names=Object.fromEntries(b.ids.map((id,i)=>[id,b.names[i]]));
 const byName=Object.fromEntries(d.byCity.map(r=>[r[0],r]));
 const ext=[Infinity,Infinity,-Infinity,-Infinity];for(const rings of Object.values(d.shapes))for(const ring of rings)for(const [x,y] of ring){ext[0]=Math.min(ext[0],x);ext[1]=Math.min(ext[1],y);ext[2]=Math.max(ext[2],x);ext[3]=Math.max(ext[3],y);}
 const k=Math.min(620/(ext[2]-ext[0]),528/(ext[3]-ext[1]));
 const xy=(x,y)=>[(x-ext[0])*k+(680-(ext[2]-ext[0])*k)/2,(ext[3]-y)*k+(580-(ext[3]-ext[1])*k)/2].map(x=>x.toFixed(2));
 const form=(id,all)=>{const select=at(id);select.append(new Option(all,''),...b.ids.map(id=>new Option(names[id],id)));return select};
 const municipality=(svg,sel)=>{const g=el('g');svg.append(g);const paths={};for(const id of b.ids){const p=el('path',{class:'map-town',d:d.shapes[id].map(r=>r.map((pt,i)=>(i?'L':'M')+xy(...pt).join(',')).join('')+'Z').join(''),'fill-rule':'evenodd',role:'button',tabindex:'0',stroke:'#69816d','stroke-width':'.9','aria-pressed':'false','aria-label':names[id]});const title=el('title');title.textContent=names[id];p.append(title);const choose=()=>{sel.value=id;sel.dispatchEvent(new Event('change'))};p.addEventListener('click',choose);p.addEventListener('keydown',e=>{if([' ','Enter'].includes(e.key)){e.preventDefault();choose()}});paths[id]=p;g.append(p)}return paths};
 const high=(paths,f,id)=>{for(const uid of b.ids){paths[uid].setAttribute('fill',f(uid));paths[uid].setAttribute('aria-pressed',String(String(uid)===id))}};
 const fire=at('car-map'), fm=form('foco-municipio','Todos os municípios'), layer=at('foco-camada'), fp=municipality(fire,fm), overlay=el('g',{'pointer-events':'none'}), dots=el('g',{'pointer-events':'none'});fire.append(overlay,dots);
 if(s){layer.append(new Option('Focos em parcelas do SIGEF Privado','sigef'));const img=el('image',{href:'sigef-cobertura.png',width:680,height:580,'pointer-events':'none'});overlay.append(img);}
 function redrawFire(){
  const id=fm.value, mode=layer.value, isSig=mode==='sigef', row=id&&byName[names[id].toUpperCase()];
  high(fp,uid=>String(uid)===id?'#afc69e':'#d5e0c8',id);
  overlay.style.display=isSig?'':'none';
  const arr=isSig?(id?s.byId[id]:s.cells):(id?d.byId[id]:d.cells);const frag=document.createDocumentFragment();
  for(const [x,y,count,c] of arr||[]){const v=mode==='all'?count:c;if(!v)continue;const [cx,cy]=xy(x,y);frag.append(el('circle',{cx,cy,r:1.2+Math.sqrt(v)*.75,fill:isSig?'#512b90':mode==='car'?'#275c41':'#a6451e',opacity:'.82'}))}
  dots.replaceChildren(frag);
  const total=row?row[1]+row[2]:d.n, hit=isSig?(id?s.hits[id]||0:s.hit):(row?row[3]:d.hit);
  at('car-status').textContent=(id?names[id]:'Marajó')+': '+(mode==='all'?n(total)+' detecções'+(row?' ('+n(row[1])+' em outubro e '+n(row[2])+' em novembro)':' em outubro e novembro'):n(hit)+' de '+n(total)+' detecções coincidem com '+(isSig?'parcelas certificadas do SIGEF Privado':'polígonos do CAR'))+'.';
  at('foco-nota').textContent=isSig?'Base INCRA/SIGEF Privado, via Ibama, consultada em 10/12/2026. Certificação de perímetro não é prova de domínio. Fora da camada não significa terra pública, nem o cruzamento indica causa ou autoria.':'Os pontos são agregados no mapa. O CAR é autodeclarado: não comprova propriedade nem indica causa ou autoria do fogo.';
 }
 fm.addEventListener('change',redrawFire);layer.addEventListener('change',redrawFire);redrawFire();
 const bm=form('boletim-municipio','Todos os municípios'), ind=at('boletim-indicador');for(const [i,v] of b.indicators.entries())ind.append(new Option(v.label,i));
 const bp=municipality(at('boletim-mapa'),bm);ind.value=String(2);
 const color=v=>v===0?'#dfddce':v<=3?'#afc69e':v<=7?'#6a9a66':'#2f674b';
 function redrawBoletim(){
  const id=bm.value,I=b.indicators[+ind.value],counts=Object.fromEntries(b.ids.map((u,i)=>[u,I.values[i]]));
  high(bp,uid=>color(counts[uid]),id);
  for(const u of b.ids){const desc=names[u]+': '+(counts[u]?counts[u]+' '+(counts[u]===1?'território':'territórios')+' com relato':'não identificado no boletim');bp[u].setAttribute('aria-label',desc);bp[u].firstChild.textContent=desc;}
  at('boletim-resultado').textContent=id?names[id]+': '+(counts[id]?counts[id]+' '+(counts[id]===1?'território registrou':'territórios registraram')+' o indicador.':'indicador não identificado no boletim.'):I.total+' territórios em '+I.municipios+' municípios, segundo o total informado no boletim.';
  at('boletim-nota').textContent='Boletim 01, p. '+I.page+' · '+I.period+'. '+(I.soma!==I.total?'A soma dos valores municipais é '+I.soma+', mas o total impresso é '+I.total+'. Mantivemos os dois sem corrigir a fonte.':'Contagem de territórios com relato, não de domicílios ou de ocorrências.');
 }
 bm.addEventListener('change',redrawBoletim);ind.addEventListener('change',redrawBoletim);redrawBoletim();
})();
