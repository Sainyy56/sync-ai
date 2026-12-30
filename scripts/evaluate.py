"""Live benchmark against a synced baseline Nimbus dataset; no fabricated results."""
import argparse,json,re,time,urllib.request
from pathlib import Path
CASES=[
 ("What is our refund policy?",["14 days","7 working days"],"Refund_Policy"),
 ("How long is the refund window?",["14 days"],"Refund_Policy"),
 ("Are gift cards refundable?",["not refundable|no"],"Refund_Policy"),
 ("What is the restocking fee?",["none|no|zero|0"],"Refund_Policy"),
 ("How are approved refunds paid?",["original payment"],"Refund_Policy"),
 ("What are our company policies on compliance?",["2,?000","5 working days","8 years","30 days","30 june"],"Compliance_Policy"),
 ("When must gifts over INR 2,000 be declared?",["5 working days"],"Compliance_Policy"),
 ("How long are customer invoices retained?",["8 years"],"Compliance_Policy"),
 ("How long is CCTV footage retained?",["30 days"],"Compliance_Policy"),
 ("Who do I report suspected compliance violations to?",["compliance officer|ethics mailbox"],"Compliance_Policy"),
 ("When is annual compliance training due?",["30 june|june 30"],"Compliance_Policy"),
 ("How many earned leaves does an intern get?",[r"\b6\b|six"],"Leave_Policy"),
 ("How many casual leaves does an intern receive?",[r"\b4\b|four"],"Leave_Policy"),
 ("How many earned leaves does a full time worker get?",[r"\b18\b|eighteen"],"Leave_Policy"),
 ("How many earned leaves may be carried forward?",[r"\b10\b|ten"],"Leave_Policy"),
 ("What is the hotel limit for grade G7 in a Tier 2 city?",["6,?400"],"Travel_Expense_Policy"),
 ("What is the meal limit for G7 in a Tier 2 city?",["1,?450"],"Travel_Expense_Policy"),
 ("What is the deadline for travel expense claims?",["30 days"],"Travel_Expense_Policy"),
 ("What should I do if I lose my laptop?",["helpdesk","2 hours"],"IT_Security_SOP|SOP-SEC-014|security steps"),
 ("What is the minimum password length?",["14 characters"],"IT_Security_SOP|SOP-SEC-014|security steps"),
 ("Is MFA mandatory?",["mandatory|required|yes"],"IT_Security_SOP|SOP-SEC-014|security steps"),
 ("When must I file a police report for laptop theft?",["24 hours"],"IT_Security_SOP|SOP-SEC-014|security steps"),
 ("What does SOP-SEC-014 cover?",["laptop","security"],"IT_Security_SOP|SOP-SEC-014|security steps"),
 ("What is the annual learning budget?",["25,?000"],"Employee_Handbook"),
 ("What are the payment terms with Kaveri Logistics?",["45 days"],"Vendor_Agreement"),
 ("When are supplier deliveries?",["tuesday","friday"],"Supplier_Email"),
 ("What dessert is served at Café Nimbus on Fridays?",["crème brûlée|creme brulee"],"Cafeteria_Notice"),
 ("What is the original 2024 refund window?",["30 days"],"Refund_Policy_2024"),
 ("What is the CEO's salary?",[],None),
 ("What is our stock option policy?",[],None),
 ("What is the company's pet insurance plan?",[],None),
 ("What is the policy on interplanetary travel?",[],None),
 ("hey",[],"GREETING"),
]
def main():
 p=argparse.ArgumentParser();p.add_argument('--url',default='http://127.0.0.1:8000');p.add_argument('--out',default='evaluation-results.json');a=p.parse_args()
 results=[]
 for q,patterns,source in CASES:
    t=time.monotonic()
    try:
      req=urllib.request.Request(a.url+'/ask',data=json.dumps({'query':q}).encode(),headers={'Content-Type':'application/json'})
      with urllib.request.urlopen(req,timeout=900) as r:out=json.load(r)
      answer=out.get('answer','');sources=out.get('sources',[])
      if source=='GREETING':ok=out.get('status')=='conversation' and not sources
      elif source is None:ok=out.get('status')=='refused' and not sources
      else:ok=out.get('status')=='answered' and all(re.search(x,answer,re.I) for x in patterns) and any(re.search(source,x,re.I) for x in sources) and bool(out.get('citations'))
      result={'question':q,'passed':ok,'expected_patterns':patterns,'expected_source':source,'response':out}
    except Exception as e:result={'question':q,'passed':False,'error':str(e)}
    result['seconds']=round(time.monotonic()-t,2);results.append(result);print(('PASS' if result['passed'] else 'FAIL'),q,flush=True)
    Path(a.out).write_text(json.dumps({'passed':sum(x['passed'] for x in results),'total':len(results),'planned':len(CASES),'results':results},indent=2,ensure_ascii=False))
 print(f"{sum(x['passed'] for x in results)}/{len(results)} passed. Review exact outputs; regex is a screening metric, not human correctness.")
if __name__=='__main__':main()
