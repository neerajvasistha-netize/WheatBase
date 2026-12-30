"""Physical marker tables among the files downloaded on 30 Dec 2026 (marker, chromosome, position, assembly)."""
import openpyxl,re,warnings,pandas as pd
warnings.filterwarnings('ignore')
U='/mnt/user-data/uploads/Downloads/'
def liu2024():
    # Liu et al. 2024 (J Integr Agric 23:1019?), Appendix H (Table S7): Affx marker, chromosome, cM, IWGSC RefSeq v2.1 position (bp)
    wb=openpyxl.load_workbook(U+'Additional_Wheat_Physical_Maps/Review_candidates/Liu_2024_BAAFS_90K_Appendices.xlsx',read_only=True,data_only=True)
    out=[]
    for r in list(wb['Appendix H'].iter_rows(values_only=True))[3:]:
        if r[0] and r[1] and r[4]:
            try: out.append((str(r[0]).strip(),str(r[1]).strip().upper(),int(float(r[4])),'RefSeq v2.1','Liu 2024 Table S7'))
            except: pass
    return out
def datasheet3():
    # Supplementary Table 3 of Data Sheet 3 (Frontiers): marker, linkage group, chromosome, cM, IWGSC RefSeq v2.0 start/end (v2.0 and v2.1 share coordinates)
    wb=openpyxl.load_workbook(U+'Map/Data Sheet 3 (1).xlsx',read_only=True,data_only=True)
    out=[]
    for r in list(wb['Supplementary Table 3'].iter_rows(values_only=True))[3:]:
        if r[0] and r[2] and r[4] not in (None,'None',''):
            try: out.append((str(r[0]).strip(),str(r[2]).strip().upper(),int(float(r[4])),'RefSeq v2.1','Data Sheet 3 Supplementary Table 3 (RefSeq v2.0)'))
            except: pass
    return out
def hu2021():
    # Hu et al. 2021 Agronomy 11:227 Table S1: iSelect 90K index, chromosome, marker ID (chr_IWBxxxxx), physical map (bp, RefSeq v1.0), two populations side by side
    wb=openpyxl.load_workbook('/tmp/hu21/agronomy-1060504 supplementary/agronomy-1060504-Table S1_20210118.xlsx',read_only=True,data_only=True)
    out=[]
    for r in list(wb.worksheets[0].iter_rows(values_only=True))[2:]:
        r=list(r)
        for off in (0,6):
            try:
                ch=str(r[off+1]).strip().upper();mk=str(r[off+2]);bp=r[off+3]
                if re.match(r'^[1-7][ABD]$',ch) and bp not in (None,''): out.append((re.sub(r'^[1-7][ABD]_','',mk),ch,int(float(bp)),'RefSeq v1.0','Hu 2021 Table S1'))
            except: pass
    return out
if __name__=='__main__':
    for f in (liu2024,datasheet3,hu2021):
        x=f();print(f.__name__,len(x),x[:2])
