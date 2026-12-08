"""Run with: python -m unittest discover -s tests -v"""
import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from planner.repository import SQLiteRepository
from planner.service import PlannerService
from planner.server import create_server

ROOT = Path(__file__).resolve().parents[1]

class StudyPlannerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.service = PlannerService(SQLiteRepository(str(Path(cls.tmp.name) / 'tests.db')))
        cls.server = create_server(cls.service, ROOT / 'static', port=0)
        cls.base = f'http://127.0.0.1:{cls.server.server_port}'
        cls.thread = threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.thread.join(timeout=3); cls.tmp.cleanup()

    def api(self,path,method='GET',payload=None):
        data=json.dumps(payload).encode() if payload is not None else None
        req=Request(self.base+path,data=data,headers={'Content-Type':'application/json'},method=method)
        try:
            with urlopen(req) as r:return r.status,json.loads(r.read())
        except HTTPError as e:return e.code,json.loads(e.read())

    def test_01_subject_validation(self):
        code,body=self.api('/api/subjects','POST',{'name':''});self.assertEqual(code,400)

    def test_02_add_subject(self):
        code,body=self.api('/api/subjects','POST',{'name':'Software Engineering'});self.assertEqual(code,201);self.assertEqual(body['id'],1)

    def test_03_duplicate_subject_rejected(self):
        code,_=self.api('/api/subjects','POST',{'name':'software engineering'});self.assertEqual(code,400)

    def test_04_view_subjects(self):
        code,body=self.api('/api/subjects');self.assertEqual(code,200);self.assertEqual(body[0]['name'],'Software Engineering')

    def test_05_invalid_subject_task(self):
        code,_=self.api('/api/tasks','POST',{'subject_id':999,'title':'Homework','kind':'assignment','due_date':'2027-01-01'});self.assertEqual(code,400)

    def test_06_invalid_date_rejected(self):
        code,_=self.api('/api/tasks','POST',{'subject_id':1,'title':'Homework','kind':'assignment','due_date':'2027-02-30'});self.assertEqual(code,400)

    def test_07_add_assignment(self):
        code,body=self.api('/api/tasks','POST',{'subject_id':1,'title':'Submit report','kind':'assignment','due_date':'2027-01-12'});self.assertEqual(code,201);self.assertEqual(body['kind'],'assignment')

    def test_08_add_exam(self):
        code,body=self.api('/api/tasks','POST',{'subject_id':1,'title':'Final exam','kind':'exam','due_date':'2027-02-01'});self.assertEqual(code,201);self.assertEqual(body['kind'],'exam')

    def test_09_view_deadlines(self):
        code,body=self.api('/api/tasks');self.assertEqual(code,200);self.assertEqual(len(body),2);self.assertEqual(body[0]['due_date'],'2027-01-12')

    def test_10_mark_completed(self):
        code,body=self.api('/api/tasks/1/status','PATCH',{'status':'completed'});self.assertEqual(code,200);self.assertEqual(body['status'],'completed')

    def test_11_mark_pending(self):
        code,body=self.api('/api/tasks/1/status','PATCH',{'status':'pending'});self.assertEqual(code,200);self.assertEqual(body['status'],'pending')

    def test_12_upcoming_tasks(self):
        code,body=self.api('/api/upcoming');self.assertEqual(code,200);self.assertTrue(any(t['title']=='Submit report' for t in body))

    def test_13_reject_invalid_status(self):
        code,_=self.api('/api/tasks/1/status','PATCH',{'status':'done'});self.assertEqual(code,400)

    def test_14_page_served(self):
        with urlopen(self.base+'/') as r:self.assertIn(b'Study Planner',r.read())

if __name__=='__main__':unittest.main()

class PlannerUnitTests(unittest.TestCase):
    """Direct service-layer unit checks without an HTTP server."""
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.service = PlannerService(SQLiteRepository(str(Path(self.temp.name) / 'unit.db')))
    def tearDown(self):
        self.temp.cleanup()
    def test_unit_empty_subject_rejected(self):
        with self.assertRaises(ValueError): self.service.create_subject({'name':'   '})
    def test_unit_subject_persistence(self):
        self.service.create_subject({'name':'Math'})
        self.assertEqual(self.service.list_subjects()[0]['name'], 'Math')
    def test_unit_bad_due_date_rejected(self):
        subject = self.service.create_subject({'name':'Math'})
        with self.assertRaises(ValueError):
            self.service.create_task({'subject_id':subject['id'],'title':'Test','kind':'exam','due_date':'2027-02-30'})
    def test_unit_mark_task_completed(self):
        subject=self.service.create_subject({'name':'Math'})
        task=self.service.create_task({'subject_id':subject['id'],'title':'Exam','kind':'exam','due_date':'2027-03-01'})
        self.assertEqual(self.service.set_task_status(task['id'],{'status':'completed'})['status'],'completed')
