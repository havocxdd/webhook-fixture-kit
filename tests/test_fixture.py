import io
import json
from contextlib import redirect_stdout
from webhook_fixture_kit.cli import main
import tempfile
import unittest
from pathlib import Path
from webhook_fixture_kit.cli import FixtureError,REDACTED,fixture,sanitize,verify,resolve,json_equal,write_new
class FixtureTests(unittest.TestCase):
    def test_cli_fixture_lifecycle(self):
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            body, saved, rules, other = [str(Path(folder) / name) for name in
                                         ("body.json", "saved.json", "rules.json", "other.json")]
            Path(body).write_text('{"event":"created","accessToken":"synthetic"}', encoding="utf-8")
            self.assertEqual(main(["make", "--body", body, "--out", saved]), 0)
            data = json.loads(Path(saved).read_text(encoding="utf-8"))
            self.assertEqual(data["request"]["body"]["accessToken"], REDACTED)
            for event, status in (("created", 0), ("deleted", 1)):
                rule = {"pointer": "/request/body/event", "equals": event}
                Path(rules).write_text(json.dumps([rule]), encoding="utf-8")
                self.assertEqual(main(["verify", saved, rules]), status)
            self.assertEqual(main(["compare", saved, saved]), 0)
            data["request"]["body"]["event"] = "deleted"
            Path(other).write_text(json.dumps(data), encoding="utf-8")
            self.assertEqual(main(["compare", saved, other]), 1)

    def test_recursive_redaction(self):
        self.assertEqual(sanitize({"items":[{"accessToken":"s","Name":"demo"}]}),{"items":[{"accessToken":REDACTED,"Name":"demo"}]})
    def test_headers(self):
        self.assertEqual(fixture({},{"Authorization":"secret","Accept":"application/json"},"POST","/hook")["request"]["headers"],{"authorization":REDACTED,"accept":"application/json"})
    def test_custom_key(self):
        self.assertEqual(fixture({"user":"id"},{},"POST","/hook",["user"])["request"]["body"]["user"],REDACTED)
    def test_url_reject(self):
        for path in ("https://a.example/","//server/","/hook?secret=1","/hook#id"):
            with self.assertRaises(FixtureError):fixture({},{},"POST",path)
    def test_duplicate_headers(self):
        with self.assertRaises(FixtureError):fixture({},{"X-Example":"a","x-example":"b"},"POST","/hook")
    def test_pointer_escapes(self):self.assertEqual(resolve({"a/b":{"~x":[7]}},"/a~1b/~0x/0"),(True,7))
    def test_invalid_pointer(self):
        with self.assertRaises(FixtureError):resolve({}, "/~2")
    def test_contract(self):
        result=verify({"x":True,"y":[1]},[{"pointer":"/x","type":"boolean"},{"pointer":"/y/0","equals":1},{"pointer":"/missing","exists":False}])
        self.assertTrue(all(r["passed"] for r in result))
    def test_wrong_type(self):self.assertFalse(verify({"x":True},[{"pointer":"/x","type":"integer"}])[0]["passed"])
    def test_no_assertion(self):
        with self.assertRaises(FixtureError):verify({},[{"pointer":""}])
    def test_compare_strict_bool(self):self.assertFalse(json_equal({"x":True},{"x":1}))
    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"fixture.json";write_new(p,"{}")
            with self.assertRaises(FileExistsError):write_new(p,"[]")
