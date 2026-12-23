"""Parse the 'Experiment location(s)' strings of WheatBase_experiment_locations.xlsx (23 Dec 2026) into site dicts.
Default rule: segments are separated by ';'. A trailing '(Country)' gives the country; 'A and B, Admin' gives two sites sharing the admin
area; 'X, Admin' with a known admin area gives locality + admin; anything else is kept as the site name exactly as the workbook prints it.
OVERRIDES holds the rows the default rule cannot read; each was checked against the workbook text."""
import re
ISO={'China':'CN','United States':'US','Germany':'DE','Mexico':'MX','Ethiopia':'ET','Bolivia':'BO','Bangladesh':'BD','Canada':'CA','India':'IN','Kenya':'KE','Russia':'RU','Australia':'AU','Switzerland':'CH','Ireland':'IE','Egypt':'EG','France':'FR','United Kingdom':'GB','Morocco':'MA','Israel':'IL','Tunisia':'TN','New Zealand':'NZ','Norway':'NO','Austria':'AT','Spain':'ES','Italy':'IT','South Korea':'KR','Denmark':'DK','Argentina':'AR','Slovakia':'SK','Belgium':'BE','Japan':'JP'}
CN={'UK':'United Kingdom'}
ADMIN={'Shandong','Anhui','Sichuan','Guizhou','Henan','Hebei','Gansu','Hubei','Xinjiang','Shaanxi','Oklahoma','Kansas','Washington','British Columbia','Alberta','Manitoba','Ontario','Queensland','New South Wales','Tasmania','Idaho','Georgia','North Dakota','North Carolina','Colorado','Illinois','Indiana','Louisiana','Arkansas','Sonora','Utah','Schleswig-Holstein','Novosibirsk region','Carlow','Buenos Aires province','Hunan','Jiangsu','South Dakota'}
def S(site=None,locality=None,admin=None,country=None,dis=None,**k):
    d={'site':site,'locality':locality,'admin':admin,'country':country}; d.update(k)
    if dis: d['dis']=dis
    return {a:b for a,b in d.items() if b not in (None,'')}
_W=re.compile(r'(University|Univ\b|Institute|Station|Farm|Research|Centre|Center|Laborator|Greenhouse|Academy|Faculty|experimental|Experiment|Field|Sciences|Agricultural|Teagasc)',re.I)
_A=re.compile(r'\b(CIMMYT|IPK|INRA|ETH|CAAS|ICAR|CRRGC|KALRO|INTA|SDSU|IFA|CENEB)\b')
class _I:
    @staticmethod
    def search(x): return _W.search(x) or _A.search(x)
INST=_I
def default(loc,countries):
    out=[]; cl=[CN.get(c.strip(),c.strip()) for c in (countries or '').split(';')] if countries else []
    for seg in [s.strip() for s in loc.split(';') if s.strip()]:
        country=None; m=re.search(r'\s*\(([^)]+)\)\s*$',seg)
        if m and CN.get(m.group(1),m.group(1)) in ISO: country=CN.get(m.group(1),m.group(1)); seg=seg[:m.start()].strip()
        if country is None and len(cl)==1: country=cl[0]
        t=[x.strip() for x in seg.split(',')]; admin=None
        if len(t)>=2 and t[-1] in ADMIN: admin=t[-1]; t=t[:-1]
        if len(t)==1:
            n=t[0]
            if ' and ' in n and not INST.search(n): 
                for x in re.split(r'\s+and\s+',n): out.append(S(locality=x,admin=admin,country=country))
            elif INST.search(n): out.append(S(site=n,admin=admin,country=country))
            else: out.append(S(locality=n,admin=admin,country=country))
        elif INST.search(t[0]) and not INST.search(t[-1]): out.append(S(site=', '.join(t[:-1]),locality=t[-1],admin=admin,country=country))
        elif INST.search(t[0]) or INST.search(t[-1]): out.append(S(site=', '.join(t),admin=admin,country=country))
        else: out.append(S(site=seg,country=country))
    return out
OVERRIDES={
 'SUP_10_3389_fgene_2022_988264':[S('CIMMYT','El Batan',country='Mexico'),S('Jiangsu Academy of Agricultural Sciences (JAAS)','Nanjing',country='China')],
 'A_blast_015':[S(locality='Okinawa',country='Bolivia'),S(locality='Quirusillas',country='Bolivia'),S(locality='Jashore',country='Bangladesh')],
 'Genes2022WB':[S(locality='Quirusillas',admin='Santa Cruz',country='Bolivia'),S(locality='Okinawa',admin='Santa Cruz',country='Bolivia'),S(locality='Jashore',country='Bangladesh')],
 'Juliana2020WB':[S(locality='Okinawa',country='Bolivia'),S(locality='Quirusillas',country='Bolivia'),S(locality='Jashore',country='Bangladesh')],
 'OA_Juliana2020genome':[S(locality='Karnal',country='India'),S(locality='Ludhiana',country='India'),S(locality='Njoro',country='Kenya'),S(locality='Celaya',country='Mexico'),S(locality='El Batan',country='Mexico'),S(locality='Toluca',country='Mexico')],
 'EX_10_1139_G00_013_TXT':[S(locality='Clermont-Ferrand',country='France',years='1994'),S(locality='Norwich',country='United Kingdom',years='1994')],
 'GM_Soleimani2022':[S(locality='Gatersleben',country='Germany'),S(locality='Ranzin',country='Germany'),S(locality='Puskin',country='Russia'),S(locality='Roshchinskiy',country='Russia'),S(locality='Novosibirsk',country='Russia')],
 'OA_Emebiri2019unrave':[S('Punjab Agricultural University','Ludhiana',country='India'),S('CIMMYT','Obregon',country='Mexico')],
 'OA_Ehn2022genome':[S(locality='Tulln',country='Austria'),S(locality='Utah',country='United States',coord_note='previously published trials (as printed in the workbook)')],
 'CGS_10471':[S(locality='Evansville',admin='Indiana',country='United States'),S(locality='Vincennes',admin='Indiana',country='United States'),S(locality='Lafayette',admin='Indiana',country='United States'),S(locality='South Perth',country='Australia')],
 'CGS_10973':[S(site='three sites in Washington (not named in the abstract)',admin='Washington',country='United States'),S(locality='Rossville',admin='Kansas',country='United States'),S(locality='Beijing',country='China')],
 'AB_Khosravizad2024':[S('Vollebekk Research Farm','Ås',country='Norway'),S('Staur Research Farm','near Hamar',country='Norway'),S('Chengdu Experimental Station','Chengdu','Sichuan',country='China')],
 'K8_yto05190159r':[S(locality='Glenlea',country='Canada',dis=['Leaf rust']),S(locality='Portage La Prairie',country='Canada',dis=['Leaf rust']),S(locality='Morden',country='Canada',dis=['Leaf rust']),
   S(locality='Creston',country='Canada',dis=['Stripe rust']),S(locality='Lethbridge',country='Canada',dis=['Stripe rust']),S(locality='Lincoln',country='New Zealand',dis=['Stripe rust']),S(locality='Njoro',country='Kenya',dis=['Stripe rust'])],
 'OA_Li2024mappin':[S(locality='Beijing',country='China',dis=['Powdery mildew']),S(locality='Changping',country='China',dis=['Powdery mildew']),S(locality='Qingshui',admin='Gansu',country='China',dis=['Stripe rust'])],
 'EX_10_21203_RS_3_RS_3896722_V1':[S(admin='Shandong',country='China',coord_note='regional description only; the paper uses BJ codes for the trials it describes as Shandong, so the province should be verified'),S(admin='Hebei',country='China',coord_note='regional description only')],
 'PM_23200200679x':[S(country='Belgium',coord_note='abstract states Belgium and multiple environments; no site named',partial=True)],
 'OS_PonceMolina2018':[S(country='Mexico',coord_note='abstract states three locations in Mexico; none named',partial=True)],
 'OA_Leonova2020genome':[S('IC&G Field 1',admin='Novosibirsk region',country='Russia'),S('IC&G Field 2',admin='Novosibirsk region',country='Russia')],
 'CGS_10914':[S(locality='Griffin',country='United States'),S(locality='Plains',admin='Georgia',country='United States')],
 'GM_Aoun2021':[S(locality=n,admin='Washington' if n=='Dayton' else None,country='United States') for n in ['Pullman','Lind','Davenport','Ritzville','Waterville','Walla Walla','Dayton']],
 'OA_Case2014mappin':[S('Whitlow Farm and Spillman Farm','near Pullman',admin='Washington',country='United States'),S(locality='Mount Vernon',admin='Washington',country='United States'),S('Central Ferry Farm',admin='Washington',country='United States'),S('Parker Farm','near Moscow',admin='Idaho',country='United States')],
 'Miedaner2013BMC':[S(locality='Cecilienkoog',country='Germany'),S('Harzhof','near Eckernförde','Schleswig-Holstein',country='Germany')],
 'EX_10_1016_J_JIA_2026_0_TXT':[S(locality='Luoning',admin='Henan',country='China'),S('Henan University of Science and Technology experimental fields','Luoyang','Henan',country='China'),S(locality='Mengjin',admin='Henan',country='China'),S(locality='Yanshi',admin='Henan',country='China')],
 'A_FHB_031':[S(locality='Fayetteville',admin='Arkansas',country='United States'),S(locality='Newport',admin='Arkansas',country='United States'),S(locality='Winnsboro',admin='Louisiana',country='United States')],
 'GM_Zhongmai':[S(locality='Luoyang',admin='Henan',country='China'),S(locality='Shangqiu',admin='Henan',country='China'),S(locality='Xinxiang',admin='Henan',country='China'),S(locality='Gaoyi',admin='Hebei',country='China')],
 'GM_Guo2026':[S('Qingshui Experimental Station',admin='Gansu',country='China'),S('Qinwangchuan Modern Agriculture Comprehensive Experimental Station',admin='Gansu',country='China')],
 'GM_Cheng2026':[S('Manas Experimental Station',admin='Xinjiang',country='China'),S('Sanping Farm Experimental Base',admin='Xinjiang',country='China')],
 'OA_Wang2025qtlmap':[S(locality='Baoding',admin='Hebei',country='China'),S(locality='Zhengzhou',admin='Henan',country='China')],
 'OA_Bo2026qtlmap':[S(locality='Xinxiang',admin='Henan',country='China'),S(locality='Baoding',admin='Hebei',country='China')],
 'GM_Zhang2026':[S(locality='Suixi',admin='Anhui',country='China'),S(locality='Hefei',admin='Anhui',country='China'),S(locality='Xinxiang',admin='Henan',country='China')],
 'OA_Cheng2022qtlmap':[S(locality=a,admin=b,country='China') for a,b in [('Mianyang','Sichuan'),('Shuangliu','Sichuan'),('Guiyang','Guizhou'),('Anshun','Guizhou')]],
 'OA_Yao2026mappinb':[S(locality=a,admin='Sichuan',country='China') for a in ['Xindu','Pixian','Mianyang','Linshui','Jitian','Xichong']],
 'EX_10_21203_RS_3_RS_2880723_V1':[S(locality='Yangling',admin='Shaanxi',country='China'),S(locality='Mianyang',admin='Sichuan',country='China'),S(locality='Wuhan',admin='Hubei',country='China')],
 'EX_10_21203_RS_3_RS_3752526_V1':[S(locality='Mianyang',admin='Sichuan',country='China'),S(locality='Yangling',admin='Shaanxi',country='China')],
 'ICARDA2021STB':[S('INRA station','Marchouch',country='Morocco'),S('INRA station','Sidi Allal Tazi',country='Morocco')],
 'OA_Kthiri2019mappin':[S('CENEB','near Ciudad Obregon','Sonora','Mexico'),S(locality='El Batán near Mexico City',country='Mexico')],
 'EX_285_A_BLANCO_2002_D_TXT':[S(locality='Valenzano (Bari)',country='Italy'),S(locality='Foggia',country='Italy'),S(locality='Gaudiano (Potenza)',country='Italy')],
 'OA_Khan2024genome':[S(locality=n,country='India',dis=d) for n,d in [('Dharwad',['Stem rust','Leaf rust']),('Mahabaleshwar',['Stem rust','Leaf rust']),('Wellington',['Stem rust','Leaf rust']),('Powarkheda',['Stem rust','Leaf rust']),('Niphad',['Stem rust','Leaf rust']),('Indore',['Stem rust']),('Pune',['Stem rust']),('Vijapur',['Stem rust']),('Karnal',['Stripe rust','Leaf rust']),('Ayodhya',['Leaf rust']),('Jammu',['Stripe rust','Leaf rust']),('Hisar',['Stripe rust','Leaf rust']),('Pantnagar',['Stripe rust','Leaf rust']),('Gurdaspur',['Stripe rust']),('Durgapura',['Stripe rust']),('Delhi',['Stripe rust']),('Bajaura',['Stripe rust']),('Malan',['Stripe rust']),('Dhaulakuan',['Stripe rust'])]],
}
