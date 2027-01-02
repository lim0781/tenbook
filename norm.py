import re
D='영일이삼사오육칠팔구'; U=['','십','백','천']; BIG=['','만','억','조']
def four(n):
    s=''
    for i,c in enumerate(reversed(str(n))):
        c=int(c)
        if c: s=('' if c==1 and i else D[c])+U[i]+s
    return s
def sino(n):
    if n==0: return '영'
    o=[];i=0
    while n:
        n,r=divmod(n,10000)
        if r: o.append(('' if r==1 and i==1 and not n else four(r))+BIG[i])
        i+=1
    return ' '.join(reversed(o))
T1=['','한','두','세','네','다섯','여섯','일곱','여덟','아홉']; T10=['','열','스물','서른','마흔','쉰','예순','일흔','여든','아흔']
def native(n):
    if n==20: return '스무'
    return T10[n//10]+T1[n%10]
NAT=['명','살','시간','시','번째','번','개','가지','권','마리','달','곳','잔','장','사람','배','건','편','벌','차례','그루','통','켤레','줄','자루','군데','방울','걸음','채','알','곡','쌍','상자','포대','글자','단어','표','집','가닥','밤','켤레','자리','그릇','송이','묶음','접시','마디','칸','문장']
NO=('개월','개국','달러','대상','장면','명령','사람들의','시그마','장면','통계','번지','배럴','편의')
BOOK=''
CHAP={'phil04','phil05','stock01','stock02','stock03','stock04'}   # '64장'이 책의 장(章)인 책
LABEL={'biz02','biz06','cult06','life05','life06','life07','life09','life10','sales03','sales04','sales08','talk01','talk05','talk06','win03','win06','win10','work06'}   # '3번'이 차례 번호인 책
HOT=r'(?<![\d,.])(1375|1350|1336|1366|1372|1332|1397|109|112|119|129)(?![\d]|,\d|\.\d|[건명개년원배쪽분점달회권대곳킬미그퍼%만천엔가집톤])'
DIG=lambda x:''.join('공일이삼사오육칠팔구'[int(c)] for c in x)
def unit(num,rest):
    """num: 문자열 숫자, rest: 뒤따르는 글. (읽기, 먹은 글자 수)"""
    neg=num.replace(',','')
    r=rest.lstrip(' '); sp=len(rest)-len(r)
    if '.' in neg:
        a,b=neg.split('.'); return sino(int(a))+' 점 '+''.join(D[int(c)] for c in b)
    if len(neg)>1 and neg[0]=='0': return ' '.join('공일이삼사오육칠팔구'[int(c)] for c in neg)
    n=int(neg)
    if r.startswith('월') and not r.startswith('월급'):
        if n==6: return '유'
        if n==10: return '시'
    if re.match(r'[만억조천백]',r):
        return '' if n==1 and r[0] in '만천백' else sino(n)
    if 0<n<100 and sp==0 and not r.startswith(NO):
        for u in NAT:
            if r.startswith(u):
                if u=='시' and n>12: break
                if u=='장' and BOOK in CHAP: break
                if u=='번' and BOOK in LABEL: break
                return native(n)
    return sino(n)
ABC=dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ','에이 비 시 디 이 에프 지 에이치 아이 제이 케이 엘 엠 엔 오 피 큐 알 에스 티 유 브이 더블유 엑스 와이 제트'.split()))
WORD={'ear':'이어','Rear':'리어','SPIN':'스핀','KIPP':'킵','Essentialism':'에센셜리즘','High':'하이','Output':'아웃풋','Management':'매니지먼트','Getting':'게팅','Things':'띵스','Done':'던','The':'더','ONE':'원','Thing':'띵','Measure':'메저','What':'왓','Matters':'매터스'}
BL='무엇무엇'
def josa(w,j):
    c=ord(w[-1])-0xAC00
    if not 0<=c<11172: return j
    b=c%28
    P={'를':('을','를'),'을':('을','를'),'는':('은','는'),'은':('은','는'),'가':('이','가'),'이':('이','가'),'와':('과','와'),'과':('과','와')}
    if j in('로','으로'): return '으로' if b not in(0,8) else '로'
    if j in P: return P[j][0 if b else 1]
    return j
def paren(m):
    a=m[1].strip(); tail=m[3] or ''; nx=m[4] or ''
    if not a: return ' '+BL+(josa(BL,tail) if tail else ' ')
    if re.fullmatch(r'[A-Z]{2,}',a): return tail
    a=norm(a)
    if tail in('라고','라는') and a[-1]=='원': tail='이'+tail
    return ', '+a+(josa(a,tail) if tail else '' if re.match('[가-힣]',nx) else ',')
def norm(t):
    t=t.replace('\u00a0',' ')
    t=re.sub(r'\s*(…+|\.{2,})\.*\s*(?=[가-힣0-9])',lambda m:', ' if m.start() else '',t); t=re.sub(r'(…+|\.{2,})\.*','.',t)
    t=t.replace('〈','').replace('〉','').replace('ㄱ과 ㅐ','기역과 애').replace(' / ',', ').replace('B-17','비 십칠').replace('N7번','엔 칠번')
    t=re.sub(r'(?<![\d가-힣])-(?=\d)','마이너스 ',t)
    t=re.sub(r'(?<=\d)mm(?![A-Za-z])',' 밀리미터',t); t=re.sub(r'(?<=\d)g(?![A-Za-z])',' 그램',t)
    t=re.sub(r'\((무엇|누구|어디|어떤 점)\)',r'\1',t); t=re.sub(r'\(\s*\)라는',BL+'이라는',t)
    t=re.sub(HOT,lambda m:DIG(m[1]),t)
    t=re.sub(r'(\d+)대 (?=\d)',r'\1 대 ',t)
    t=re.sub(r'\([A-Z]{2,}\)(?=[\'’]?[가-힣])','',t)
    t=re.sub(r'(원\))면(?=\s)',r'\1이면',t)
    t=re.sub(r'_+|○+|△+',BL+' ',t); t=re.sub(BL+r' (를|을|는|은|가|이)(?=\s)',lambda m:BL+josa(BL,m[1]),t)
    t=re.sub(r'(?<![\d,])(\d{6,})(?=번)',lambda m:''.join('공일이삼사오육칠팔구'[int(c)] for c in m[1])+' ',t)
    t=re.sub(r'(\d+)(?=번 (?:답안|문제|문항))',lambda m:sino(int(m[1])),t)
    t=re.sub(r'(\d+)(?=장의 연구|장에 대표)',lambda m:sino(int(m[1])),t)
    t=re.sub(r'(?<![\d.])1배','일 배',t)
    t=re.sub(r'(?<![\d,])(\d?[1-9])대(?![가-힣]*들)',lambda m:native(int(m[1]))+' 대' ,t); t=re.sub(r'(\d,\d{3}|\d00)대',r'\1 대',t)
    t=re.sub(r'(?<=\S)\+',' 플러스',t); t=re.sub(r'\+(?=\S)','플러스 ',t)
    t=re.sub(r'(\S+) = ',lambda m:m[1]+josa(m[1],'은')+' ',t)
    t=re.sub(r'(\d{3,4})-(\d{3,4})(-\d{4})?',lambda m:' '.join('공일이삼사오육칠팔구'[int(c)] if c!='-' else ',' for c in m[0]),t)
    t=re.sub(r'(?<=\d)\s*km(?![A-Za-z])','킬로미터',t); t=re.sub(r'(?<=\d)\s*kg(?![A-Za-z])',' 킬로그램',t); t=re.sub(r'(?<=\d)\s*cm(?![A-Za-z])',' 센티미터',t)
    t=t.replace('%포인트',' 퍼센트포인트').replace('%p',' 퍼센트포인트').replace('%',' 퍼센트')
    t=re.sub(r'(?<![\d/])(\d{1,2})/(\d{1,2})(?![\d/])',lambda m:sino(int(m[2]))+' 분의 '+sino(int(m[1])),t)
    t=re.sub(r'(?<=\d)\s*/\s*(?=\d)',' 대 ',t)
    # 범위 1~5쪽: 앞 숫자에도 뒤의 단위를 적용
    def rng(m):
        rest=t2[m.end():]; return unit(m[1],rest)+'에서 '+m[2]
    t2=t
    t=re.sub(r'(\d[\d,.]*\d|\d)\s*~\s*(\d)',rng,t)
    t=t.replace('~','에서 ')
    out='';i=0
    for m in re.finditer(r'\d+(?:,\d{3})*(?:\.\d+)?',t):
        out+=t[i:m.start()]; rest=t[m.end():]; r=unit(m[0],rest)
        if out and re.search(r'[가-힣]$',out) and r: out+=' '
        out+=r
        if r and re.match(r'(명|살|시간|시(?!월)|번|개|가지|권|마리|달|곳|잔|장|사람|배|건|편|퍼|원|달러|센트|분|초|년|쪽|주|점|킬로|리터|볼트|미터|센티|단계|학년|차|회|세|등|비트|인)',rest): out+=' '
        i=m.end()
    t=out+t[i:]
    t=re.sub(r'[A-Za-z]+',lambda m:WORD.get(m[0]) or ''.join(ABC[c] for c in m[0].upper()),t)
    t=t.replace('+',' 더하기 ').replace('×',' 곱하기 ').replace('=',' 는 ').replace('→',', ').replace('·',', ').replace('&',' 앤 ').replace('_',' 빈칸 ').replace('○','동그라미').replace('△','세모').replace(':',', ')
    t=re.sub(r'(빈칸\s*)+','빈칸 ',t)
    t=re.sub(r'\s*\(([^)]*)\)([\'’]?)(으로|라고|라는|이라고|이라는|[을를은는이가와과로](?![가-힣]))?(?=(.?))',paren,t)
    t=re.sub(r'[『』「」“”"‘’\'※]','',t)
    t=re.sub(r'\.{2,}','.',t); t=re.sub(r',\s*([,.?!])',r'\1',t); t=re.sub(r',\s*$','.',t); t=re.sub(r'^[\s,.]+','',t); t=re.sub(r'\s+([,.?!])',r'\1',t)
    return re.sub(r'\s+',' ',t).strip()
def end(t): return t if re.search(r'[.?!]$',t) else t+'.'
def spoken(u,book=''):
    """읽을 글 조각 목록 [(글, 뒤에 둘 쉼 초)]"""
    global BOOK; BOOK=book; k=u['k']
    if k=='h2': return [(end(norm(u['t'])),.9)]
    if k=='h3': return [(end(norm(u['t'])),.7)]
    if k=='s': return [(end(norm(u['t'])),.75 if u['e'] else .32)]
    o=[]
    if u['cap']: o.append((end({'tb':'표, ','bar':'그림, ','flow':'순서, '}[k]+norm(u['cap'])),.5))
    for r in u['r']:
        c=[norm(x).rstrip('.') for x in r if x.strip() and x.strip()!='-']
        if k=='bar': s=', '.join(c)
        else: s=c[0]+('. ' if k=='flow' else ', ')+'. '.join(c[1:]) if len(c)>1 else c[0]
        o.append((end(s),.4))
    o[-1]=(o[-1][0],.9); return o
