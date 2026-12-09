import openpyxl,glob,json,warnings,os
warnings.filterwarnings('ignore')
D='/mnt/user-data/uploads/Downloads/WheatBase_Extracted_Data/'
S={};L=[];C=[]
for f in sorted(glob.glob(D+'[0-2][0-9]_*.xlsx')):
    cat=os.path.basename(f)[:-5]
    wb=openpyxl.load_workbook(f,read_only=True)
    for name,store in [('Studies','S'),('Published_Loci_and_Stats','L'),('Independent_and_v21_Coords','C')]:
        if name not in wb.sheetnames: continue
        rows=list(wb[name].iter_rows(values_only=True)); H=rows[0]
        for r in rows[1:]:
            d={h:(v if v is None or isinstance(v,(int,float)) else str(v)) for h,v in zip(H,r)}; d['_cat']=cat
            if store=='S': S.setdefault(d['Study_ID'],d)
            elif store=='L': L.append(d)
            else: C.append(d)
json.dump({'S':S,'L':L,'C':C},open('all.json','w'))
print(len(S),len(L),len(C))
