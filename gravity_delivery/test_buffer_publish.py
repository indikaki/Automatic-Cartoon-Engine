import datetime as dt
import unittest
from unittest.mock import patch
import buffer_publish as b

class TestDelivery(unittest.TestCase):
    day = dt.date(2099,1,1)
    def post(self, slot=1, status="scheduled", text=None, due=None):
        return {"id":"x", "text":text or b.marker(self.day,slot), "status":status,
                "dueAt":(due or b.due_at(self.day,slot)).isoformat()}
    def test_slots(self):
        self.assertEqual(b.due_at(self.day,1).astimezone(b.UTC).hour,6)
        self.assertEqual(b.due_at(self.day,1).astimezone(b.UTC).minute,30)
        self.assertEqual(b.due_at(self.day,3).hour,22)
    def test_missing_and_present(self):
        self.assertFalse(b.existing([],self.day,1))
        self.assertTrue(b.existing([self.post()],self.day,1))
        self.assertFalse(b.existing([self.post()],self.day,2))
    def test_error_and_incorrect_time_stop(self):
        for post in [self.post(status="error"),self.post(due=b.due_at(self.day,2)),
                     self.post(status="sent")]:
            with self.assertRaises(SystemExit):
                b.existing([post],self.day,1)
    def test_duplicate_hash_or_marker(self):
        post=self.post()
        with self.assertRaises(SystemExit):
            b.existing([post,post],self.day,1)
        with self.assertRaises(SystemExit):
            b.existing([self.post(text="#GClip0123456789abcdef")],self.day,1,
                       "#GClip0123456789abcdef")
    def test_pagination(self):
        p=self.post()
        pages=[{"posts":{"edges":[{"node":p}],"pageInfo":{"hasNextPage":True,"endCursor":"a"}}},
               {"posts":{"edges":[],"pageInfo":{"hasNextPage":False,"endCursor":None}}}]
        with patch.object(b,"api",side_effect=pages) as api:
            self.assertEqual(b.recent("o","c"),[p])
            self.assertIn('after:"a"',api.call_args.args[0])
    def test_audit_only_does_not_publish(self):
        with patch.dict(b.os.environ,{"DELIVERY":"audit"}), patch.object(b,"channel",return_value=("o","c")), patch.object(b,"recent",return_value=[]), patch.object(b,"upload") as upload, patch.object(b,"schedule") as schedule:
            b.main()
            upload.assert_not_called()
            schedule.assert_not_called()
    def test_future_marker_sent_even_if_due_changed(self):
        post=self.post(status="sent",due=dt.datetime.now(b.UTC)-dt.timedelta(days=1))
        self.assertEqual(b.audit([post]), [b.marker(self.day,1)])
    def test_mutation_must_return_scheduled(self):
        with patch.object(b,"api",return_value={"createPost":{"post":self.post(status="sent")}}):
            with self.assertRaises(SystemExit):
                b.schedule("c","text","asset",b.due_at(self.day,1).isoformat())
if __name__ == "__main__":
    unittest.main()
