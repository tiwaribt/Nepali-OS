#!/usr/bin/env python3
"""Nova ERP Nepal + CRM — offline local ERP for any Nepali business.
Developed by ::Balram.Com.Np:: - An OS for all Nepali.
Finance, stock/inventory, POS/VAT billing, payroll, CRM leads/pipeline,
AI smart alerts/insights (rule-based local; model features via Nova AI).
Data: SQLite in ~/.local/share/nova-erp/ (local only, no credentials)."""
import argparse, csv, datetime, html, io, json, os, sqlite3, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

DB = Path(os.environ.get("NOVA_ERP_DB",
        Path.home()/".local/share/nova-erp/nova-erp.sqlite"))
BUSINESS_TYPES = ["retail/kirana","wholesale","pharmacy","restaurant/cafe",
 "hotel","school","clinic","hardware","clothing","electronics",
 "agriculture","manufacturing","services","cooperative"]
SCHEMA = """
CREATE TABLE IF NOT EXISTS business(id INTEGER PRIMARY KEY, name TEXT,
 type TEXT, pan TEXT, address TEXT, phone TEXT, fiscal_year TEXT);
CREATE TABLE IF NOT EXISTS accounts(code TEXT PRIMARY KEY, name TEXT, type TEXT);
CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY, sku TEXT UNIQUE,
 name TEXT, unit TEXT DEFAULT 'pcs', cost REAL DEFAULT 0, price REAL DEFAULT 0,
 stock REAL DEFAULT 0, reorder REAL DEFAULT 5, godown TEXT DEFAULT 'Main',
 expiry TEXT, batch TEXT);
CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY, name TEXT,
 phone TEXT, email TEXT, pan TEXT, address TEXT, segment TEXT, dues REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS suppliers(id INTEGER PRIMARY KEY, name TEXT,
 phone TEXT, pan TEXT, dues REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS invoices(id INTEGER PRIMARY KEY, no TEXT UNIQUE,
 date TEXT, date_bs TEXT, customer_id INTEGER, subtotal REAL, discount REAL,
 vat REAL, total REAL, paid REAL, payment TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS invoice_items(invoice_id INTEGER, item_id INTEGER,
 qty REAL, rate REAL, amount REAL);
CREATE TABLE IF NOT EXISTS purchases(id INTEGER PRIMARY KEY, date TEXT,
 supplier_id INTEGER, total REAL, vat REAL, status TEXT);
CREATE TABLE IF NOT EXISTS journal(id INTEGER PRIMARY KEY, date TEXT,
 account TEXT, debit REAL, credit REAL, memo TEXT);
CREATE TABLE IF NOT EXISTS employees(id INTEGER PRIMARY KEY, name TEXT,
 role TEXT, salary REAL, ssf TEXT, cit TEXT, epf TEXT);
CREATE TABLE IF NOT EXISTS leads(id INTEGER PRIMARY KEY, name TEXT, phone TEXT,
 source TEXT, stage TEXT DEFAULT 'new', value REAL DEFAULT 0, notes TEXT,
 followup TEXT, score INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, title TEXT, due TEXT,
 customer_id INTEGER, done INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS tickets(id INTEGER PRIMARY KEY, customer_id INTEGER,
 subject TEXT, status TEXT DEFAULT 'open', notes TEXT);
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, ts TEXT, action TEXT);
"""
def db():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    c.executescript(SCHEMA)
    if not c.execute("SELECT count(*) FROM accounts").fetchone()[0]:
        c.executemany("INSERT INTO accounts VALUES(?,?,?)", [
          ("1000","Cash/Bank","asset"),("1100","Receivables","asset"),
          ("1200","Inventory","asset"),("2000","Payables","liability"),
          ("2100","VAT Payable","liability"),("3000","Capital","equity"),
          ("4000","Sales","income"),("5000","COGS","expense"),
          ("5100","Expenses","expense"),("5200","Payroll","expense")])
    c.commit(); return c
def audit(c, action):
    c.execute("INSERT INTO audit(ts,action) VALUES(?,?)",
              (datetime.datetime.now().isoformat(timespec="seconds"), action))
def add_item(c, sku, name, price, cost=0, stock=0, unit="pcs", reorder=5):
    c.execute("INSERT INTO items(sku,name,unit,cost,price,stock,reorder) VALUES(?,?,?,?,?,?,?)"
              " ON CONFLICT(sku) DO UPDATE SET name=excluded.name,price=excluded.price,"
              "cost=excluded.cost,stock=stock+excluded.stock",
              (sku,name,unit,cost,price,stock,reorder)); audit(c,f"item {sku}"); c.commit()
def add_customer(c, name, phone="", pan="", segment="retail"):
    cur=c.execute("INSERT INTO customers(name,phone,pan,segment) VALUES(?,?,?,?)",
                  (name,phone,pan,segment)); audit(c,f"customer {name}"); c.commit()
    return cur.lastrowid
def add_lead(c, name, phone="", source="walk-in", value=0):
    score = min(100, 30 + (20 if phone else 0) + (30 if value>10000 else 10 if value else 0))
    cur=c.execute("INSERT INTO leads(name,phone,source,value,score) VALUES(?,?,?,?,?)",
                  (name,phone,source,value,score)); audit(c,f"lead {name}"); c.commit()
    return cur.lastrowid
def create_invoice(c, customer_id, lines, discount=0, paid=0, payment="cash",
                   date_bs="", vat_rate=0.13):
    """lines: [(sku, qty)] -> VAT invoice, deducts stock, journal entry."""
    subtotal=0; resolved=[]
    for sku,qty in lines:
        it=c.execute("SELECT * FROM items WHERE sku=?",(sku,)).fetchone()
        if not it: raise ValueError(f"item not found: {sku}")
        if it["stock"] < qty: raise ValueError(f"low stock {sku}: {it['stock']} < {qty}")
        amt=qty*it["price"]; subtotal+=amt; resolved.append((it,qty,amt))
    taxable=max(0,subtotal-discount); vat=round(taxable*vat_rate,2)
    total=round(taxable+vat,2)
    no="INV-"+datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    cur=c.execute("INSERT INTO invoices(no,date,date_bs,customer_id,subtotal,"
      "discount,vat,total,paid,payment,status) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
      (no,datetime.date.today().isoformat(),date_bs,customer_id,subtotal,
       discount,vat,total,paid,payment,"paid" if paid>=total else "due"))
    inv=cur.lastrowid
    for it,qty,amt in resolved:
        c.execute("INSERT INTO invoice_items VALUES(?,?,?,?,?)",(inv,it["id"],qty,it["price"],amt))
        c.execute("UPDATE items SET stock=stock-? WHERE id=?",(qty,it["id"]))
    dues=total-paid
    if dues: c.execute("UPDATE customers SET dues=dues+? WHERE id=?",(dues,customer_id))
    today=datetime.date.today().isoformat()
    c.executemany("INSERT INTO journal(date,account,debit,credit,memo) VALUES(?,?,?,?,?)",
      [(today,"1000",paid,0,no),(today,"1100",dues,0,no),
       (today,"4000",0,taxable,no),(today,"2100",0,vat,no)])
    audit(c,f"invoice {no} total {total}"); c.commit()
    return {"no":no,"subtotal":subtotal,"discount":discount,"vat":vat,
            "total":total,"paid":paid,"dues":dues}
def ai_insights(c):
    """Built-in smart rules (local, no model needed). Labelled as such."""
    out=[]
    for it in c.execute("SELECT * FROM items WHERE stock<=reorder"):
        out.append(f"⚠ Low stock / स्टक कम: {it['name']} ({it['sku']}) = {it['stock']} {it['unit']} — reorder suggested")
    for cu in c.execute("SELECT * FROM customers WHERE dues>0 ORDER BY dues DESC LIMIT 5"):
        out.append(f"💰 Dues priority / बक्यौता: {cu['name']} रु {cu['dues']:.2f} — follow-up suggested")
    for ld in c.execute("SELECT * FROM leads WHERE stage NOT IN ('won','lost') ORDER BY score DESC LIMIT 5"):
        out.append(f"🎯 Lead score {ld['score']}: {ld['name']} ({ld['stage']}) — quotation/follow-up suggested")
    row=c.execute("SELECT COALESCE(SUM(total),0) t, COALESCE(SUM(vat),0) v, count(*) n FROM invoices").fetchone()
    out.append(f"📊 Sales summary: {row['n']} invoices, total रु {row['t']:.2f}, VAT रु {row['v']:.2f}")
    dup=c.execute("SELECT name,count(*) n FROM customers GROUP BY lower(name) HAVING n>1").fetchall()
    for d in dup: out.append(f"🔁 Possible duplicate customer: {d['name']} x{d['n']}")
    return out
def report(c):
    sales=c.execute("SELECT COALESCE(SUM(total),0) FROM invoices").fetchone()[0]
    vat=c.execute("SELECT COALESCE(SUM(vat),0) FROM invoices").fetchone()[0]
    stock=c.execute("SELECT COALESCE(SUM(stock*cost),0) FROM items").fetchone()[0]
    dues=c.execute("SELECT COALESCE(SUM(dues),0) FROM customers").fetchone()[0]
    leads=c.execute("SELECT stage,count(*) FROM leads GROUP BY stage").fetchall()
    return {"sales_total":sales,"vat_total":vat,"stock_value_cost":stock,
            "customer_dues":dues,"leads_by_stage":dict(leads),
            "items":c.execute("SELECT count(*) FROM items").fetchone()[0],
            "customers":c.execute("SELECT count(*) FROM customers").fetchone()[0]}
def export_csv(c, table):
    rows=c.execute(f"SELECT * FROM {table}").fetchall()
    buf=io.StringIO(); w=csv.writer(buf)
    if rows: w.writerow(rows[0].keys()); w.writerows([tuple(r) for r in rows])
    return buf.getvalue()

PAGE="""<!DOCTYPE html><html lang="ne"><head><meta charset="utf-8">
<title>Nova ERP Nepal + CRM</title><style>
body{{font-family:sans-serif;margin:0;background:#eef3f8;color:#14202e}}
header{{background:#336699;color:#fff;padding:20px 28px}}
main{{max-width:1100px;margin:auto;padding:24px;display:grid;gap:18px}}
.card{{background:#fff;border-radius:16px;padding:20px;box-shadow:0 2px 10px #0002}}
table{{border-collapse:collapse;width:100%}}td,th{{padding:8px;border-bottom:1px solid #dde5ee;text-align:left}}
a.btn{{background:#336699;color:#fff;padding:9px 16px;border-radius:10px;text-decoration:none}}
</style></head><body><header><h1>Nova ERP Nepal + CRM</h1>
<p>Finance · Stock · POS/VAT · Payroll · CRM · AI Insights — offline local data</p>
<p><b>Developed by ::Balram.Com.Np::</b> · An OS for all Nepali / सबै नेपालीका लागि OS</p></header>
<main>{body}</main></body></html>"""
def table_html(c, sql):
    rows=c.execute(sql).fetchall()
    if not rows: return "<p>—</p>"
    head="".join(f"<th>{html.escape(k)}</th>" for k in rows[0].keys())
    body="".join("<tr>"+"".join(f"<td>{html.escape(str(r[k]))}</td>" for k in r.keys())+"</tr>" for r in rows)
    return f"<table><tr>{head}</tr>{body}</table>"
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_GET(self):
        c=db(); path=urlparse(self.path).path
        rep=report(c); insights="<br>".join(html.escape(x) for x in ai_insights(c))
        body=f"""<section class=card><h2>Dashboard / ड्यासबोर्ड</h2>
        <p>Sales रु {rep['sales_total']:.2f} · VAT रु {rep['vat_total']:.2f} ·
        Stock value रु {rep['stock_value_cost']:.2f} · Dues रु {rep['customer_dues']:.2f}</p>
        <p>Business types: {', '.join(BUSINESS_TYPES)}</p></section>
        <section class=card><h2>🤖 AI Insights (built-in smart rules, local)</h2><p>{insights}</p></section>
        <section class=card><h2>Stock / स्टक</h2>{table_html(c,"SELECT sku,name,unit,price,stock,reorder,godown,expiry FROM items")}</section>
        <section class=card><h2>Customers / ग्राहक</h2>{table_html(c,"SELECT id,name,phone,pan,segment,dues FROM customers")}</section>
        <section class=card><h2>Invoices / विजक</h2>{table_html(c,"SELECT no,date,date_bs,subtotal,vat,total,paid,payment,status FROM invoices ORDER BY id DESC LIMIT 20")}</section>
        <section class=card><h2>CRM Leads / Pipeline</h2>{table_html(c,"SELECT id,name,phone,source,stage,value,score,followup FROM leads ORDER BY score DESC")}</section>
        <section class=card><h2>Finance / वित्त</h2>{table_html(c,"SELECT account,SUM(debit) debit,SUM(credit) credit FROM journal GROUP BY account")}</section>"""
        data=PAGE.format(body=body).encode()
        self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Content-Length",str(len(data))); self.end_headers(); self.wfile.write(data)

def main():
    ap=argparse.ArgumentParser(description="Nova ERP Nepal + CRM — Developed by ::Balram.Com.Np::")
    ap.add_argument("cmd",nargs="?",default="serve",
      choices=["serve","init","add-item","add-customer","add-lead","invoice",
               "report","insights","export","demo"])
    ap.add_argument("args",nargs="*"); ap.add_argument("--port",type=int,default=8765)
    a=ap.parse_args(); c=db()
    if a.cmd=="serve":
        print(f"Nova ERP Nepal + CRM: http://127.0.0.1:{a.port}/  (Ctrl+C stop)")
        HTTPServer(("127.0.0.1",a.port),Handler).serve_forever()
    elif a.cmd=="init":
        name=a.args[0] if a.args else "My Business"
        btype=a.args[1] if len(a.args)>1 else "retail/kirana"
        c.execute("INSERT INTO business(name,type,fiscal_year) VALUES(?,?,?)",(name,btype,"2083/84"));c.commit()
        print(f"Business ready: {name} ({btype}) DB={DB}")
    elif a.cmd=="add-item":
        sku,name,price=a.args[0],a.args[1],float(a.args[2])
        stock=float(a.args[3]) if len(a.args)>3 else 0
        cost=float(a.args[4]) if len(a.args)>4 else 0
        add_item(c,sku,name,price,cost,stock); print("item saved",sku)
    elif a.cmd=="add-customer":
        print("customer id",add_customer(c,a.args[0],a.args[1] if len(a.args)>1 else ""))
    elif a.cmd=="add-lead":
        print("lead id",add_lead(c,a.args[0],a.args[1] if len(a.args)>1 else "",
              value=float(a.args[2]) if len(a.args)>2 else 0))
    elif a.cmd=="invoice":
        cid=int(a.args[0]); lines=[]
        for part in a.args[1].split(","):
            sku,qty=part.split(":"); lines.append((sku,float(qty)))
        paid=float(a.args[2]) if len(a.args)>2 else 0
        print(json.dumps(create_invoice(c,cid,lines,paid=paid),ensure_ascii=False))
    elif a.cmd=="report": print(json.dumps(report(c),ensure_ascii=False,indent=2))
    elif a.cmd=="insights": print("\n".join(ai_insights(c)))
    elif a.cmd=="export": print(export_csv(c,a.args[0] if a.args else "items"))
    elif a.cmd=="demo":
        add_item(c,"RICE-25","चामल 25kg Rice",1800,1500,20)
        add_item(c,"OIL-1","तेल 1L Oil",320,260,3)
        cid=add_customer(c,"Ram Bahadur","9800000000")
        lid=add_lead(c,"Sita Sharma","9811111111",value=25000)
        inv=create_invoice(c,cid,[("RICE-25",2),("OIL-1",1)],paid=2000)
        print("lead",lid,"invoice",inv)
        print(json.dumps(report(c),ensure_ascii=False))
        print("\n".join(ai_insights(c)))
if __name__=="__main__": main()
