"""Local webhook fixture generation and contract verification."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

REDACTED="[REDACTED]"
SENSITIVE={"authorization","cookie","setcookie","apikey","xapikey","accesstoken","refreshtoken","token","secret","clientsecret","password","signature","xhubsignature","xhubsignature256","stripesignature","xwebhooksignature","email","phone","address","ssn","creditcard","cardnumber"}
TYPES={"object":dict,"array":list,"string":str,"number":(int,float),"integer":int,"boolean":bool,"null":type(None)}
MAX_BYTES=8*1024*1024
class FixtureError(ValueError):pass

def read_json(path):
    with Path(path).open("rb") as f: raw=f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:raise FixtureError("input exceeds 8 MiB")
    try:return json.loads(raw,parse_constant=lambda x: (_ for _ in ()).throw(FixtureError("nonfinite JSON number")))
    except (UnicodeError,json.JSONDecodeError,RecursionError) as exc:raise FixtureError("invalid JSON input") from exc

def normalized(key):return re.sub(r"[^a-z0-9]","",key.casefold())

def sensitive(key,extras):
    norm=normalized(key)
    return norm in SENSITIVE or norm in extras or any(norm.endswith(x) for x in ("token","secret","password","signature","apikey"))

def sanitize(value,extras=frozenset()):
    if isinstance(value,dict):
        return {k:REDACTED if sensitive(k,extras) else sanitize(v,extras) for k,v in value.items()}
    if isinstance(value,list):return [sanitize(v,extras) for v in value]
    return value

def fixture(body,headers,method,path,extra_keys=()):
    if not isinstance(headers,dict) or any(not isinstance(k,str) or not isinstance(v,str) for k,v in headers.items()):
        raise FixtureError("headers must be a JSON object of string values")
    if method not in {"POST","PUT","PATCH","GET","DELETE","HEAD","OPTIONS"}:raise FixtureError("invalid method")
    uri=urlsplit(path)
    if not path.startswith("/") or path.startswith("//") or uri.scheme or uri.netloc or uri.query or uri.fragment:
        raise FixtureError("path must be a relative HTTP path without query parameters or fragments")
    extras={normalized(k) for k in extra_keys}
    header_map={}
    for key,value in headers.items():
        key=key.lower()
        if key in header_map:raise FixtureError("duplicate case-insensitive header")
        header_map[key]=REDACTED if sensitive(key,extras) else value
    return {"schema_version":1,"request":{"method":method,"path":path,"headers":header_map,"body":sanitize(body,extras)}}

def decode_pointer(pointer):
    if not isinstance(pointer,str):raise FixtureError("pointer must be a string")
    if pointer=="":return []
    if not pointer.startswith("/"):raise FixtureError("JSON pointer must be empty or start with /")
    result=[]
    for part in pointer[1:].split("/"):
        if re.search(r"~(?![01])",part):raise FixtureError("invalid JSON pointer escape")
        result.append(part.replace("~1","/").replace("~0","~"))
    return result

def resolve(data,pointer):
    for segment in decode_pointer(pointer):
        if isinstance(data,dict) and segment in data:data=data[segment]
        elif isinstance(data,list) and re.fullmatch(r"0|[1-9][0-9]*",segment) and len(segment)<16 and int(segment)<len(data):data=data[int(segment)]
        else:return False,None
    return True,data

def json_equal(a,b):
    if isinstance(a,bool) or isinstance(b,bool):return type(a) is type(b) and a==b
    if isinstance(a,dict) and isinstance(b,dict):return a.keys()==b.keys() and all(json_equal(a[k],b[k]) for k in a)
    if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(json_equal(x,y) for x,y in zip(a,b))
    return a==b

def correct_type(value,wanted):
    expected=TYPES[wanted]
    if wanted in {"number","integer"} and isinstance(value,bool):return False
    return isinstance(value,expected)

def verify(data,rules):
    if not isinstance(rules,list):raise FixtureError("assertions must be a JSON array")
    results=[]
    for i,rule in enumerate(rules,1):
        if not isinstance(rule,dict) or "pointer" not in rule or not set(rule)<={"pointer","exists","type","equals"}:
            raise FixtureError(f"invalid rule {i}")
        if not {"exists","type","equals"}.intersection(rule):raise FixtureError(f"rule {i} has no assertion")
        if "exists" in rule and type(rule["exists"]) is not bool:raise FixtureError(f"invalid exists in rule {i}")
        if "type" in rule and (not isinstance(rule["type"],str) or rule["type"] not in TYPES):raise FixtureError(f"unknown type in rule {i}")
        found,value=resolve(data,rule["pointer"])
        checks=[]
        if "exists" in rule:checks.append(found==rule["exists"])
        if "type" in rule:checks.append(found and correct_type(value,rule["type"]))
        if "equals" in rule:checks.append(found and json_equal(value,rule["equals"]))
        results.append({"rule":i,"pointer":rule["pointer"],"passed":all(checks)})
    return results

def dump(value):return json.dumps(value,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)

def write_new(path,content):
    # Avoid overwriting original payloads or existing fixtures.
    with Path(path).open("x",encoding="utf-8") as f:f.write(content+"\n")

def main(argv=None):
    p=argparse.ArgumentParser(description="Prepare shareable webhook fixtures and validate contracts offline.")
    sub=p.add_subparsers(dest="command",required=True)
    c=sub.add_parser("make");c.add_argument("--body",required=True);c.add_argument("--headers")
    c.add_argument("--method",default="POST");c.add_argument("--path",default="/webhook")
    c.add_argument("--redact-key",action="append",default=[]);c.add_argument("--out",required=True)
    v=sub.add_parser("verify");v.add_argument("fixture");v.add_argument("rules");v.add_argument("--json",action="store_true")
    diff=sub.add_parser("compare");diff.add_argument("expected");diff.add_argument("actual")
    a=p.parse_args(argv)
    try:
        if a.command=="make":
            data=fixture(read_json(a.body),read_json(a.headers) if a.headers else {},a.method,a.path,a.redact_key)
            write_new(a.out,dump(data));print("Fixture written. Review all values before sharing.");return 0
        if a.command=="verify":
            results=verify(read_json(a.fixture),read_json(a.rules))
            if a.json:print(dump(results))
            else:
                for r in results:print(f"{'PASS' if r['passed'] else 'FAIL'} rule {r['rule']} {r['pointer']}")
                print(f"{sum(r['passed'] for r in results)}/{len(results)} passed")
            return int(not all(r["passed"] for r in results))
        same=json_equal(read_json(a.expected),read_json(a.actual))
        print("Fixtures match" if same else "Fixtures differ");return int(not same)
    except (OSError,ValueError,RecursionError) as exc:
        print(f"webhook-fixture-kit: {exc}",file=sys.stderr);return 2
