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


class TestDailyEnqueue(unittest.TestCase):
    day = dt.date(2099,1,1)

    def test_queue_times_keep_existing_colombo_schedule(self):
        self.assertEqual(b.scheduled_due(self.day,1),dt.datetime.combine(self.day,dt.time(12),b.COLOMBO))
        self.assertEqual(b.scheduled_due(self.day,2),dt.datetime.combine(self.day,dt.time(18),b.COLOMBO))
        self.assertEqual(b.scheduled_due(self.day,3),dt.datetime.combine(self.day,dt.time(22),b.COLOMBO))

    def test_existing_scheduled_post_is_idempotent(self):
        digest="#GClip0123456789abcdef"
        post={"text":f"{b.marker(self.day,1)} {b.release_marker(self.day,1)} {digest}",
              "status":"scheduled","dueAt":b.scheduled_due(self.day,1).isoformat()}
        self.assertTrue(b.enqueue_existing([post],self.day,1,digest))
        with self.assertRaises(SystemExit):
            b.enqueue_existing([post,dict(post)],self.day,1,digest)

    def test_legacy_future_marker_does_not_block_new_random_clip(self):
        post={"text":b.marker(self.day,1),"status":"sent",
              "dueAt":(dt.datetime.now(b.UTC)-dt.timedelta(days=1)).isoformat()}
        self.assertFalse(b.enqueue_existing([post],self.day,1,"#GClipabcdef01234567"))

    def test_same_video_hash_is_never_reuploaded(self):
        digest="#GClipabcdef01234567"
        post={"text":f"{b.marker(self.day,1)} {digest}","status":"sent",
              "dueAt":(dt.datetime.now(b.UTC)-dt.timedelta(days=1)).isoformat()}
        with self.assertRaises(SystemExit):
            b.enqueue_existing([post],self.day,1,digest)

    def test_unmarked_post_already_occupying_slot_is_not_duplicated(self):
        post={"text":"Existing scheduled TikTok post","status":"scheduled",
              "dueAt":b.scheduled_due(self.day,1).isoformat()}
        self.assertTrue(b.enqueue_existing([post],self.day,1))

    def test_hash_used_in_another_slot_fails_closed(self):
        digest="#GClip0123456789abcdef"
        post={"text":f"{b.release_marker(self.day,2)} {digest}",
              "status":"scheduled","dueAt":b.scheduled_due(self.day,2).isoformat()}
        with self.assertRaises(SystemExit):
            b.enqueue_existing([post],self.day,1,digest)

    def test_failed_existing_post_requires_review(self):
        post={"text":b.release_marker(self.day,1),"status":"error",
              "dueAt":b.scheduled_due(self.day,1).isoformat()}
        with self.assertRaises(SystemExit):
            b.enqueue_existing([post],self.day,1)

class TestTimedRelease(unittest.TestCase):
    day = dt.date(2099,1,1)
    def test_window(self):
        due=dt.datetime.combine(self.day,dt.time(12),b.COLOMBO)
        self.assertFalse(b.release_window(due-dt.timedelta(seconds=1),1))
        self.assertTrue(b.release_window(due,1))
        self.assertFalse(b.release_window(due+dt.timedelta(minutes=90),1))
        self.assertFalse(b.release_window(due,2))
    def test_legacy_not_reused(self):
        old={"text":"#GC980101R1 #GClip0123456789abcdef","status":"sent"}
        self.assertFalse(b.release_existing([old],self.day,1))
        with self.assertRaises(SystemExit):
            b.release_existing([old],self.day,1,"#GClip0123456789abcdef")

    def test_same_day_legacy_slot_prevents_duplicate(self):
        old={"text":b.marker(self.day,1),"status":"sent"}
        self.assertTrue(b.release_existing([old],self.day,1))
        with self.assertRaises(SystemExit):
            b.release_existing([dict(old),dict(old)],self.day,1)

    def test_same_day_legacy_error_requires_review(self):
        old={"text":b.marker(self.day,1),"status":"error"}
        with self.assertRaises(SystemExit):
            b.release_existing([old],self.day,1)
    def test_release_is_idempotent(self):
        post={"text":b.release_marker(self.day,1),"status":"sent"}
        self.assertTrue(b.release_existing([post],self.day,1))
        with self.assertRaises(SystemExit):
            b.release_existing([post,post],self.day,1)
    def test_share_now(self):
        with patch.object(b,"api",return_value={"createPost":{"post":{"id":"p","status":"sending"}}}) as api:
            b.share_now("c","text","asset")
            self.assertIn("mode:shareNow",api.call_args.args[0])
            self.assertNotIn("dueAt:",api.call_args.args[0])
