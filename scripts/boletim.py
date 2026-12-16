from pathlib import Path
import csv, json
# Transcrição das tabelas do Boletim 01, pp. 2–18. 0 = "não identificado".
names=['Afuá','Anajás','Bagre','Breves','Cachoeira do Arari','Chaves','Curralinho','Gurupá','Melgaço','Muaná','Oeiras do Pará','Ponta de Pedras','Portel','Salvaterra','Santa Cruz do Arari','São Sebastião da Boa Vista','Soure']
ids=[1500305,1500701,1501105,1501808,1502004,1502509,1502806,1503101,1504505,1504901,1505205,1505700,1505809,1506302,1506401,1507706,1507904]
entries=[
('Fumaça de queimadas',90,17,[1,10,6,4,9,7,3,4,8,9,5,5,6,3,1,4,5]),
('Seca de corpos d’água e poços',76,16,[1,11,4,4,7,6,2,5,7,4,5,6,6,1,0,3,4]),
('Seca que limitou a agricultura',94,16,[1,11,7,4,7,8,4,5,8,8,5,6,10,3,0,3,4]),
('Seca que dificultou a pesca',74,16,[1,9,5,4,6,7,3,5,9,4,5,5,3,2,0,3,3]),
('Salinização da água',47,12,[0,10,2,2,8,4,0,2,3,0,2,5,1,3,0,0,5]),
('Relato de contaminação da água por produtos químicos',31,13,[0,1,1,0,6,2,1,2,5,3,3,0,2,1,0,2,2]),
('Relato de poluição na água',70,16,[1,10,4,2,6,3,4,3,9,8,4,3,7,1,0,2,3]),
('Altas temperaturas em terra',116,17,[1,11,7,4,10,10,4,5,15,11,5,6,13,3,1,5,5]),
('Altas temperaturas na água',80,17,[1,10,7,4,5,8,2,5,9,2,5,6,6,3,1,2,4]),
('Relatos de sintomas e doenças',95,16,[1,11,7,4,6,7,4,5,10,8,5,5,10,3,0,4,5]),
('Ventos fortes com danos',55,14,[0,6,0,4,3,4,2,5,6,5,2,6,5,1,0,1,5]),
('Queimadas descontroladas',75,17,[1,10,5,4,5,4,3,2,10,4,4,5,6,2,1,4,5]),
('Ocorrência de chuvas',52,13,[0,3,4,4,9,1,1,4,9,6,4,0,5,0,0,1,2]),
('Escassez de alimentos',70,16,[1,11,6,4,3,5,2,4,8,4,4,5,7,2,0,2,2]),
('Seca que dificultou deslocamentos',61,16,[1,11,1,1,6,7,2,5,5,0,4,6,5,1,1,4,1]),
('Interrupção de energia ou internet',72,15,[1,5,4,4,9,2,2,4,13,5,5,0,8,3,0,2,5]),
('Erosão de margens e praias',74,14,[1,9,4,4,9,7,4,5,7,8,3,0,5,3,0,0,5]),
]
for i,(label,total,municipios,v) in enumerate(entries,1):
 assert len(v)==17 and sum(x>0 for x in v)==municipios,(i,v)
 if sum(v)!=total: print('Divergência',i,sum(v),total)
data=[dict(label=label,total=total,soma=sum(v),municipios=m,page=i+2,values=v,period=('1–15 set. de 2026, conforme p. 17' if i==15 else '1º set.–31 out. de 2026')) for i,(label,total,m,v) in enumerate(entries)]
Path('dist/boletim-dados.js').write_text('window.BOLETIM_MARAJO = '+json.dumps(dict(names=names,ids=ids,indicators=data),ensure_ascii=False,separators=(',',':'))+';\n')
with open('dist/indicadores-boletim.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['Código IBGE','Município','Indicador','Territórios com relato','Página','Período indicado']);w.writerows((uid,n,d['label'],x,d['page'],d['period']) for d in data for uid,n,x in zip(ids,names,d['values']))
