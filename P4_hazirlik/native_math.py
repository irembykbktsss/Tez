"""Native OMML equations for the P4 planning documents (render-verified)."""
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


def r(text):
    node=OxmlElement('m:r')
    t=OxmlElement('m:t');t.text=text;node.append(t)
    return node


def fill(parent,content):
    if isinstance(content,str): parent.append(r(content))
    elif isinstance(content,(list,tuple)):
        for child in content:fill(parent,child)
    else:parent.append(content)
    return parent


def sub(base,index):
    n=OxmlElement('m:sSub');n.append(fill(OxmlElement('m:e'),base));n.append(fill(OxmlElement('m:sub'),index));return n


def sup(base,index):
    n=OxmlElement('m:sSup');n.append(fill(OxmlElement('m:e'),base));n.append(fill(OxmlElement('m:sup'),index));return n


def frac(num,den):
    n=OxmlElement('m:f');n.append(fill(OxmlElement('m:num'),num));n.append(fill(OxmlElement('m:den'),den));return n


def summation(lower,body,upper=None):
    n=OxmlElement('m:nary');pr=OxmlElement('m:naryPr')
    ch=OxmlElement('m:chr');ch.set(qn('m:val'),'∑');pr.append(ch)
    lim=OxmlElement('m:limLoc');lim.set(qn('m:val'),'undOvr');pr.append(lim)
    if upper is None:
        h=OxmlElement('m:supHide');h.set(qn('m:val'),'1');pr.append(h)
    n.append(pr);n.append(fill(OxmlElement('m:sub'),lower));n.append(fill(OxmlElement('m:sup'),upper or ''))
    n.append(fill(OxmlElement('m:e'),body));return n


def bracket(body,left='(',right=')'):
    n=OxmlElement('m:d');pr=OxmlElement('m:dPr')
    for tag,value in [('begChr',left),('endChr',right)]:
        x=OxmlElement('m:'+tag);x.set(qn('m:val'),value);pr.append(x)
    n.append(pr);n.append(fill(OxmlElement('m:e'),body));return n


def phi(x):return ['φ',bracket(x)]
def z():return sub('z','t')
def a():return sub('α','t')
def w():return sub('w','t')
def mu(t):return sub('μ',t)


def lines(key):
    if key=='jensen':
        return [[*phi(summation('t ∈ B',[a(),z()])), ' ≤ ',summation('t ∈ B',[a(),*phi(z())])],
                [a(),' ≥ 0,     ',summation('t ∈ B',a()),' = 1']]
    if key=='gap':
        return [[sub('G','B'),' = P − max(0, P − N) = min(P, N)'],
                [sub('G','B'),' = ',frac([summation('t ∈ B',[a(),bracket(z(),'|','|')]),' − ',bracket(summation('t ∈ B',[a(),z()]),'|','|')],'2')]]
    if key=='weight_split':
        return [[summation('t ∈ B',[w(),*phi(z())]),' − W',*phi(mu('u')),' = ',sub('J','B'),' + W',bracket([*phi(mu('w')),' − ',*phi(mu('u'))],'[',']')],
                [sub('J','B'),' = ',summation('t ∈ B',[w(),*phi(z())]),' − W',*phi(mu('w')),' ≥ 0']]
    if key=='model':
        return [[sub('N','i'),'(R) = {j ∈ A : j ≠ i, d(i,j) ≤ R}'],
                [sub('c','it'),' = ρ',summation(['j ∈ ',sub('N','i'),'(R)'],sub('a','jt')),
                 ',     ',sub('e','it'),' = max',bracket(['0, ',sub('x','it'),' − ',sub('c','it')])]]
    if key=='score':
        return [[sup(sub('g','i'),'(r)'),'(s) = ',summation('ℓ = 6',sup(sub('e','i,s+ℓ'),'(r)'),'23')],
                [sup(sub('S','i'),'(r)'),' = ',summation(['s ∈ ',sub('S','train')],[sub('p','s'),sup(sub('g','i'),'(r)'),'(s)']),',     ',summation('s',sub('p','s')),' = 1']]
    if key=='metric':
        return [[sub('C','m'),' = ',frac('1',['|F| |S|']),summation('i ∈ F',summation('s ∈ S',['1{ i ∈ ',sub('K','m'),' } ',sup(sub('g','i'),'(5)'),'(s)']))],
                [sub('D','m,b'),' = ',sub('C','m'),' − ',sub('C','b')]]
    raise ValueError(key)


def add_equation(doc,key):
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    eq=OxmlElement('m:oMath')
    arr=OxmlElement('m:eqArr')
    for line in lines(key):arr.append(fill(OxmlElement('m:e'),line))
    eq.append(arr);p._p.append(eq)
    return p
