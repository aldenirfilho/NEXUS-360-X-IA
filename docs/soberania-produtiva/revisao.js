'use strict';
const el=id=>document.getElementById(id);
let ficha;
const moeda=n=>(n/100).toLocaleString('pt-BR',{style:'currency',currency:'BRL'});
function centavos(id){
 const input=el(id);
 return input.value!==''&&input.validity.valid?Math.round(100*input.valueAsNumber):null;
}
function avaliar(){
 const custo=centavos('custo'), beneficio=centavos('beneficio');
 const marcado=id=>el(id).checked;
 const verificacoes=Object.fromEntries(['tecnico','revisor','qualidade','incidente','consenso'].map(k=>[k,marcado(k)]));
 const pendencias=[];
 if(!ficha){el('parecer').textContent='Abra uma ficha da oficina para iniciar a revisão.';return}
 const r=testar(ficha);
 if(ficha.modo==='exemplo')pendencias.push('Exemplo fictício. Abra uma nova ficha na oficina para registrar o piloto.');
 if(ficha.atraso)pendencias.push('Simulação de atraso. Revise a versão com atraso adicional zero.');
 if(r.completas<3)pendencias.push('Faltam dados nas fichas.');
 else {
  if(r.perda)pendencias.push('Uma alternativa anterior deixou de atender.');
  if(r.agora<=r.antes)pendencias.push('A cobertura não aumentou.');
 }
 if(!verificacoes.tecnico||!verificacoes.revisor)pendencias.push('Falta uma das duas revisões.');
 if(!verificacoes.qualidade)pendencias.push('Qualidade ainda sem confirmação.');
 if(!verificacoes.incidente)pendencias.push('Perda evitada sem evidência suficiente.');
 if(!verificacoes.consenso)pendencias.push('Reconciliar e arquivar os pareceres.');
 if(custo===null||beneficio===null)pendencias.push('Confira os dois valores em reais.');
 else if(beneficio<=custo)pendencias.push('O benefício não supera o custo adicional.');
 const saldo=(custo!==null&&beneficio!==null)?beneficio-custo:null;
 el('saldo').textContent=saldo===null?'Saldo em aberto.':'Saldo informado de '+moeda(saldo)+'. Verifique os comprovantes e a estimativa.';
 const decisao=pendencias.length?'Não ampliar nesta revisão.':'Critérios declarados atendidos. A oficina pode deliberar sobre um segundo ciclo. Esta ficha não aprova gastos.';
 el('parecer').textContent=decisao;
 el('faltas').replaceChildren(...pendencias.map(m=>{let li=document.createElement('li');li.textContent=m;return li}));
 return {protocolo:'sobral-revisao-1',ficha,verificacoes,custoCentavos:custo,beneficioCentavos:beneficio,saldoCentavos:saldo,pendencias,decisao};
}
importar(f=>{
 ficha=f;el('revisao').reset();
 const r=testar(f);
 el('contagem').textContent=(f.modo==='campo'?'Declaração de campo':'Exemplo fictício')+' • atraso adicional de '+f.atraso+' dia(s) • '+(r.completas===3?'cobertura inicial de '+r.antes+'/3 e cobertura testada de '+r.agora+'/3':'comparação pendente');
 r.resultados.forEach((x,i)=>{
  const p=f.pecas[i],d=v=>v===null?'?':v;
  el('linha'+i).textContent='Estoque de '+d(p.dias)+' dia(s), prazo de '+d(p.prazo)+' dia(s). '+x.texto;
 });
 el('campos').disabled=false;el('salvar').disabled=false;avaliar();
});
el('revisao').oninput=avaliar;
el('salvar').onclick=()=>{if(ficha&&el('revisao').reportValidity())baixar(avaliar(),'parecer-sobral-'+ficha.modo+'.json')};
el('imprimir').onclick=()=>window.print();
avaliar();
