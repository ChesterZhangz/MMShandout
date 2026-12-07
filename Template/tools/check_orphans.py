import subprocess,re,sys,glob
head=re.compile(r'^(一|二|三|四|五|六|七|八|九|十)、|^\d+．\S|^例\s*\d+|^【(分析|解析|点评|讲授)】$|^结论\s*\d+')
for pdf in sys.argv[1:]:
    n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',pdf],capture_output=True,text=True).stdout).group(1))
    issues=[]
    for p in range(1,n+1):
        txt=subprocess.run(['pdftotext','-f',str(p),'-l',str(p),'-layout',pdf,'-'],capture_output=True,text=True).stdout
        lines=[l.strip() for l in txt.split('\n') if l.strip()]
        lines=[l for l in lines if not re.match(r'^MMS 一轮复习',l) and not re.match(r'^\d+\s*/\s*\d+$',l)]
        if not lines: issues.append((p,'EMPTY')); continue
        last=lines[-1]
        if head.match(last) and len(last)<40:
            issues.append((p,'last line: '+last))
    print(pdf.split('/')[-2]+'/'+pdf.split('/')[-1], n, 'pages', issues if issues else 'OK')
