function plot(s){
  const weekly=s.rows.filter(r=>r[1]==="Semanal"), daily=s.rows.filter(r=>r[1]==="Por saldo");
  document.querySelector("#legend").textContent="Verde: revisão semanal · Azul: revisão por saldo · Produtos na ordem da tabela";
  chart([{color:"#21735f",values:weekly.map(r=>r[4])},{color:"#476b98",values:daily.map(r=>r[4])}],weekly.map(r=>r[0].slice(0,3)),null,false);
}
const fmt = x => typeof x === "number" ? x.toLocaleString("pt-BR",{maximumFractionDigits:5}) : x;
const canvas = document.querySelector("canvas");
function chart(series, labels, threshold, line){
  const width=canvas.clientWidth, height=235, left=64, bottom=34;
  const ratio=window.devicePixelRatio || 1;
  canvas.width=width*ratio; canvas.height=height*ratio;
  const ctx=canvas.getContext("2d");ctx.scale(ratio,ratio);
  const w=width-left-14,h=height-bottom-15;
  const max=Math.max(0.00001,threshold||0,...series.flatMap(s=>s.values))*1.06;
  const y=v=>15+h*(1-v/max);
  const step=w/labels.length;
  ctx.font="12px system-ui";ctx.textAlign="right";
  for(let i=0;i<=4;i++){
    const val=max*i/4;
    ctx.fillStyle="#43595a";ctx.fillText(fmt(Number(val.toPrecision(3))),left-7,y(val)+4);
    ctx.strokeStyle="#d3ddd8";ctx.beginPath();ctx.moveTo(left,y(val));ctx.lineTo(left+w,y(val));ctx.stroke();
  }
  series.forEach((s,j)=>{
    ctx.fillStyle=s.color;ctx.strokeStyle=s.color;ctx.lineWidth=2;ctx.beginPath();
    s.values.forEach((v,i)=>{
      if(line){const x=left+(i+0.5)*step; if(i===0)ctx.moveTo(x,y(v));else ctx.lineTo(x,y(v));}
      else {const bar=step*0.76/series.length;ctx.fillRect(left+(i+0.12)*step+j*bar,y(v),bar,h+15-y(v));}
    });
    if(line) ctx.stroke();
  });
  if(threshold!==null){ctx.setLineDash([5,3]);ctx.strokeStyle="#ad4828";ctx.beginPath();ctx.moveTo(left,y(threshold));ctx.lineTo(left+w,y(threshold));ctx.stroke();ctx.setLineDash([]);}
  ctx.fillStyle="#43595a";ctx.textAlign="center";
  const stride=Math.ceil(labels.length/Math.max(2,Math.floor(w/40)));
  labels.forEach((l,i)=>{if(i%stride===0)ctx.fillText(l,left+(i+0.5)*step,height-9);});
}
async function start(){
  const response=await fetch("dados.json");
  if(!response.ok)throw Error("Dados indisponíveis");
  const data=await response.json(), select=document.querySelector("select");
  for(const key of Object.keys(data))select.add(new Option(key,key));
  select.value=document.body.dataset.default;
  function draw(){
    const scenario=data[select.value];
    const cards=document.querySelector("#cards");cards.replaceChildren();
    for(const [name,value] of scenario.cards){const card=document.createElement("article"),n=document.createElement("strong");n.textContent=fmt(value);card.append(name,n);cards.append(card);}
    const body=document.querySelector("tbody");body.replaceChildren();
    for(const row of scenario.rows){const tr=body.insertRow();for(const cell of row)tr.insertCell().textContent=fmt(cell);}
    plot(scenario);
  }
  select.onchange=draw;new ResizeObserver(()=>plot(data[select.value])).observe(canvas.parentElement);draw();
}
start().catch(()=>document.querySelector("#error").textContent="Falha ao carregar os dados. Atualize a página.");

