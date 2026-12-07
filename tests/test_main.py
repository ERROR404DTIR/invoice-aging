import csv
import io
import unittest
from main import run

class ProjectTests(unittest.TestCase):
    def test_sample(self):
        rows = list(csv.DictReader(io.StringIO("invoice,due_date,amount,paid\nA-1,2099-01-01,120,false\n")))
        result = run(rows)
        assert result['outstanding']==120.0

if __name__ == "__main__":
    unittest.main()
