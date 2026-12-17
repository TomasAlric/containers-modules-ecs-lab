
import hashlib
import io
import json
import unittest
import zipfile

from evidence import decode


def archive(rows):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for name, content in rows:
            z.writestr(name, content)
    content = data.getvalue()
    return content, "sha256:" + hashlib.sha256(content).hexdigest()


class Evidence(unittest.TestCase):
    def test_payload_and_digest(self):
        data, sha = archive([("ecs-evidence.json", json.dumps({"schema": 1}))])
        self.assertEqual(decode(data, sha), {"schema": 1})
        with self.assertRaises(RuntimeError):
            decode(data, "sha256:" + "0" * 64)

    def test_unknown_paths_and_limits(self):
        for rows in [
            [("../ecs-evidence.json", "{}")],
            [("ecs-evidence.json", "{}"), ("unknown", "{}")],
            [("ecs-evidence.json", " " * 65537)],
        ]:
            with self.assertRaises(RuntimeError):
                decode(*archive(rows))


if __name__ == "__main__":
    unittest.main()
