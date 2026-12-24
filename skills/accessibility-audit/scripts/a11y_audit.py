#!/usr/bin/env python3
"""Audit accessibility HTML tĩnh: alt/label/contrast khai báo/focus/ARIA/heading. Không thực thi JS, không network."""
import json, re, sys
from html.parser import HTMLParser
from pathlib import Path
NAMED={"black":(0,0,0),"white":(255,255,255),"red":(255,0,0),"green":(0,128,0),"blue":(0,0,255),
"gray":(128,128,128),"grey":(128,128,128),"yellow":(255,255,0),"silver":(192,192,192),"navy":(0,0,128)}
def parse_color(s):
    if not s: return None
    s=s.strip().lower()
    if s in NAMED: return NAMED[s]
    m=re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})",s)
    if m:
        h=m.group(1)
        if len(h)==3: h="".join(c*2 for c in h)
        return tuple(int(h[i:i+2],16) for i in (0,2,4))
    m=re.fullmatch(r"rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*[\d.]+)?\)",s)
    if m: return tuple(int(x) for x in m.groups())
    return None
def _lum(rgb):
    def f(c):
        c=c/255; return c/12.92 if c<=0.03928 else ((c+0.055)/1.055)**2.4
    r,g,b=[f(c) for c in rgb]; return 0.2126*r+0.7152*g+0.0722*b
def contrast(fg,bg):
    l1,l2=_lum(fg),_lum(bg); hi,lo=max(l1,l2),min(l1,l2); return (hi+0.05)/(lo+0.05)
def style_map(style):
    d={}
    for part in (style or "").split(";"):
        if ":" in part:
            k,v=part.split(":",1); d[k.strip().lower()]=v.strip().lower().replace("!important","").strip()
    return d
class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.els=[]; self.stack=[]; self.texts=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs); self.els.append((tag,a,self.getpos()[0])); self.stack.append((tag,a))
    def handle_startendtag(self,tag,attrs): self.els.append((tag,dict(attrs),self.getpos()[0]))
    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0]==tag: del self.stack[i:]; break
    def handle_data(self,data):
        if data.strip() and self.stack: self.texts.append((self.stack[-1][0],self.stack[-1][1],data.strip()))
def issue(c,m,s="error",line=None): return {"code":c,"severity":s,"message":m,"line":line}
def audit(html):
    p=P(); p.feed(html); out=[]; els=p.els
    html_attrs=next((a for t,a,_ in els if t=="html"),None)
    if html_attrs is None: out.append(issue("NO_HTML","Không có thẻ <html>"))
    elif not html_attrs.get("lang"): out.append(issue("LANG","<html> thiếu lang"))
    if not any(t=="title" for t,_,_ in els): out.append(issue("TITLE","Thiếu <title>"))
    label_for={a.get("for") for t,a,_ in els if t=="label" and a.get("for")}
    ids={}
    for t,a,ln in els:
        if a.get("id"):
            if a["id"] in ids: out.append(issue("DUP_ID",f"id trùng: {a['id']}",line=ln))
            ids[a["id"]]=(t,ln)
    prev_h=0
    for t,a,ln in els:
        if t=="img":
            if "alt" not in a: out.append(issue("IMG_ALT","<img> thiếu alt",line=ln))
            elif a.get("alt","").strip().lower() in ("image","img","photo","picture","ảnh","hinh"): out.append(issue("ALT_VAGUE","alt quá chung chung","warning",ln))
        if t in ("input","select","textarea"):
            typ=(a.get("type") or "text").lower()
            if typ not in ("hidden","submit","button","reset","image"):
                labelled=(a.get("id") in label_for) or a.get("aria-label") or a.get("aria-labelledby")
                if not labelled: out.append(issue("LABEL",f"<{t}> thiếu label/aria-label",line=ln))
                if a.get("placeholder") and not labelled: out.append(issue("PLACEHOLDER_LABEL","placeholder không thay label được",line=ln))
        if t=="a" and not a.get("href"): out.append(issue("A_HREF","<a> thiếu href (không focus được bằng bàn phím)","warning",ln))
        ti=a.get("tabindex")
        if ti is not None:
            try:
                if int(ti)>0: out.append(issue("TABINDEX","tabindex dương phá thứ tự focus tự nhiên",line=ln))
            except ValueError: out.append(issue("TABINDEX_BAD","tabindex không phải số",line=ln))
        if a.get("onclick") and t not in ("button","a","input","select","textarea") and a.get("role") not in ("button","link"):
            out.append(issue("CLICK_DIV",f"<{t} onclick> không phải phần tử tương tác/role button",line=ln))
        if a.get("role")=="button" and ti is None and t not in ("button","a"):
            out.append(issue("ROLE_FOCUS","role=button nhưng không tabindex (không focus được)",line=ln))
        st=style_map(a.get("style",""))
        if st.get("outline") in ("none","0","0px") and "outline" not in (a.get("class") or ""):
            out.append(issue("FOCUS_OUTLINE","outline:none xoá dấu focus bàn phím",line=ln))
        fg=parse_color(st.get("color")); bg=parse_color(st.get("background-color") or st.get("background"))
        if fg and bg:
            ratio=contrast(fg,bg)
            large=False
            fs=st.get("font-size","")
            m=re.match(r"([\d.]+)px",fs)
            if m and float(m.group(1))>=24: large=True
            need=3.0 if large else 4.5
            if ratio<need: out.append(issue("CONTRAST",f"Contrast khai báo {ratio:.2f}:1 < {need}:1 (WCAG AA)",line=ln))
        if re.fullmatch(r"h[1-6]",t):
            lvl=int(t[1])
            if prev_h and lvl>prev_h+1: out.append(issue("HEADING_SKIP",f"Heading nhảy h{prev_h}→h{lvl}",line=ln))
            prev_h=lvl
        for ref_attr in ("aria-labelledby","aria-describedby"):
            for ref in (a.get(ref_attr) or "").split():
                if ref and ref not in ids: out.append(issue("ARIA_REF",f"{ref_attr} trỏ tới id không tồn tại: {ref}",line=ln))
        if a.get("aria-hidden")=="true" and (ti is not None and str(ti)!="-1" or t in ("a","button","input")):
            out.append(issue("ARIA_HIDDEN_FOCUS","aria-hidden nhưng vẫn focus được",line=ln))
    # nút/link không có text truy cập được (thô theo text trực tiếp)
    text_by_id={}
    for t,a,txt in p.texts:
        if t in ("button","a") and txt: text_by_id[id(a)]=txt
    for t,a,ln in els:
        if t in ("button","a") and not a.get("aria-label") and not a.get("aria-labelledby") and id(a) not in text_by_id:
            # có thể chứa span con có text — chỉ cảnh báo
            out.append(issue("NO_ACCESSIBLE_NAME",f"<{t}> có thể thiếu tên truy cập (text/aria-label)","warning",ln))
    if not any(t in ("main","nav","header","footer") or a.get("role")=="main" for t,a,_ in els):
        out.append(issue("LANDMARK","Thiếu landmark main/nav/header/footer","warning"))
    return out
def main(argv):
    if len(argv)!=2: print("Dùng: a11y_audit.py <page.html>"); return 2
    iss=audit(Path(argv[1]).read_text(encoding="utf-8",errors="replace"))
    errs=[x for x in iss if x["severity"]=="error"]
    print(json.dumps({"ok":not errs,"errors":len(errs),"warnings":len(iss)-len(errs),"issues":iss},ensure_ascii=False,indent=2))
    return 0 if not errs else 1
if __name__=="__main__": raise SystemExit(main(sys.argv))
