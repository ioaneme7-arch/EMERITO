import json,re,os
from datetime import datetime,timezone
from pathlib import Path
import requests
from bs4 import BeautifulSoup
SOURCE=os.getenv("CATALOG_SOURCE","https://usfansfashion.com/")
OUT=Path("data/products.json")
HEADERS={"User-Agent":"Mozilla/5.0 (compatible; USFansRadar/1.0)"}
def category(name):
 n=name.lower()
 rules=[("Zapatillas",r"shoe|sneaker|jordan|air force|runner|boot"),("Camisetas",r"shirt|tee|polo|t-shirt"),("Sudaderas",r"hoodie|sweater|sweatshirt"),("Conjuntos",r"set|tracksuit|suit"),("Equipaciones",r"jersey|kit|football|soccer"),("Pantalones",r"pant|jean|trouser"),("Shorts",r"short"),("Chaquetas",r"jacket|coat|vest"),("Relojes",r"watch"),("Bolsos",r"bag|backpack"),("Tecnología",r"tech|iphone|electronic"),("Accesorios",r"belt|wallet|cap|hat|glasses|accessor")]
 for c,p in rules:
  if re.search(p,n): return c
 return "Otros"
def main():
 response=requests.get(SOURCE,headers=HEADERS,timeout=35); response.raise_for_status()
 soup=BeautifulSoup(response.text,"html.parser"); found={}
 for a in soup.select("a[href]"):
  href=a.get("href",""); text=" ".join(a.get_text(" ",strip=True).split())
  img=a.find("img"); name=(img.get("alt","").strip() if img else "") or re.split(r"\$\s?\d",text)[0].strip()
  if len(name)<3: continue
  price_match=re.search(r"\$\s?([0-9]+(?:\.[0-9]+)?)",text)
  image=(img.get("src") or img.get("data-src")) if img else None
  url=requests.compat.urljoin(SOURCE,href)
  if url in found: continue
  combined=(text+" "+name).lower()
  sales_match=re.search(r"(\d[\d,]*)\s*(?:sales|sold)",text,re.I)
  rating_match=re.search(r"([0-5](?:\.\d)?)\s*(?:/\s*5|★|stars)",text,re.I)
  found[url]={"id":url,"name":name[:180],"category":category(name),"price":float(price_match.group(1)) if price_match else None,"currency":"USD","image":requests.compat.urljoin(SOURCE,image) if image else None,"url":url,"source":"USFans Fashion","is_bestseller":any(t in combined for t in ("best selling","bestseller","best seller")),"sales":int(sales_match.group(1).replace(",","")) if sales_match else None,"rating":float(rating_match.group(1)) if rating_match else None}
 products=[p for p in found.values() if p["name"] and ("product" in p["url"] or p["image"])]
 if not products: raise RuntimeError("No se detectaron tarjetas de producto; se conserva el último catálogo.")
 OUT.parent.mkdir(exist_ok=True)
 payload={"updated_at":datetime.now(timezone.utc).isoformat(),"source":SOURCE,"products":products,"notes":"Sales and ratings remain null when the source does not publish them."}
 OUT.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding="utf-8")
 print(f"Productos: {len(products)}")
if __name__=="__main__": main()
