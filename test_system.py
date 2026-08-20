"""
Automated Test Suite for Campus Service Feedback System (PS-18)
Verifies all functional and non-functional requirements.
"""
import unittest
import json
import io
import csv
from app import app
import models

class CampusFeedbackSystemTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()

    def test_01_index_page(self):
        """Test home page loads successfully."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'CampusPulse', response.data)
        self.assertIn(b'Student Feedback', response.data)
        self.assertIn(b'Admin Dashboard', response.data)

    def test_02_get_services(self):
        """FR-001 & FR-006: View available campus services with calculated average ratings."""
        response = self.client.get('/api/services')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertGreater(data['count'], 0)
        
        # Check service attributes
        service = data['data'][0]
        self.assertIn('name', service)
        self.assertIn('category', service)
        self.assertIn('average_rating', service)
        self.assertIn('total_reviews', service)

    def test_03_submit_anonymous_feedback(self):
        """FR-002, FR-003, FR-004: Submit rating and optional comments anonymously."""
        services_res = self.client.get('/api/services')
        service_id = json.loads(services_res.data)['data'][0]['id']

        payload = {
            'service_id': service_id,
            'rating': 5,
            'aspect_cleanliness': 5,
            'aspect_speed': 4,
            'aspect_staff': 5,
            'aspect_accessibility': 5,
            'category_tag': 'Food Quality',
            'comments': 'Test automated submission: Outstanding service and fast checkout!'
        }
        response = self.client.post('/api/feedback', 
                                    data=json.dumps(payload), 
                                    content_type='application/json')
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertIn('tracking_code', data['data'])
        self.assertTrue(data['data']['tracking_code'].startswith('FB-'))

        # Check tracking endpoint
        tracking_code = data['data']['tracking_code']
        track_res = self.client.get(f'/api/feedback/track/{tracking_code}')
        self.assertEqual(track_res.status_code, 200)
        track_data = json.loads(track_res.data)
        self.assertTrue(track_data['success'])
        self.assertEqual(track_data['data']['rating'], 5)
        self.assertEqual(track_data['data']['comments'], payload['comments'])

    def test_04_validation_handling(self):
        """Test input error handling for invalid ratings or missing service."""
        # Missing service_id
        res1 = self.client.post('/api/feedback', data=json.dumps({'rating': 4}), content_type='application/json')
        self.assertEqual(res1.status_code, 400)

        # Invalid rating > 5
        res2 = self.client.post('/api/feedback', data=json.dumps({'service_id': 1, 'rating': 99}), content_type='application/json')
        self.assertEqual(res2.status_code, 400)

    def test_05_admin_feedback_filtering(self):
        """FR-005: Query feedback list with multi-parameter filtering."""
        response = self.client.get('/api/feedback?rating=5')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        for item in data['data']:
            self.assertEqual(item['rating'], 5)

    def test_06_analytics_summary(self):
        """FR-005 & FR-006: Aggregate analytics metrics and aspect breakdown."""
        response = self.client.get('/api/analytics/summary?days=30')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        summary = data['data']
        self.assertIn('total_feedback', summary)
        self.assertIn('average_rating', summary)
        self.assertIn('satisfaction_rate', summary)
        self.assertIn('rating_distribution', summary)
        self.assertIn('services_performance', summary)

    def test_07_analytics_trends(self):
        """Time-series trend calculation."""
        response = self.client.get('/api/analytics/trends?days=14')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertIsInstance(data['data'], list)

    def test_08_manager_response_and_status(self):
        """Feedback triage and official manager response posting."""
        # Get first feedback item
        feed_res = self.client.get('/api/feedback?limit=1')
        feedback_item = json.loads(feed_res.data)['data'][0]
        fb_id = feedback_item['id']

        # Post response
        resp_payload = {
            'responder_name': 'Dr. Marcus Vance',
            'responder_role': 'Director of Campus Services',
            'message': 'We have reviewed this feedback and taken corrective measures.',
            'status': 'Resolved'
        }
        post_res = self.client.post(f'/api/feedback/{fb_id}/respond',
                                    data=json.dumps(resp_payload),
                                    content_type='application/json')
        self.assertEqual(post_res.status_code, 201)

        # Update status
        patch_res = self.client.patch(f'/api/feedback/{fb_id}/status',
                                      data=json.dumps({'status': 'Resolved', 'admin_notes': 'Verified resolved.'}),
                                      content_type='application/json')
        self.assertEqual(patch_res.status_code, 200)

        # Verify feedback detail has the response
        detail_res = self.client.get(f'/api/feedback/{fb_id}')
        detail_data = json.loads(detail_res.data)
        self.assertEqual(detail_data['data']['status'], 'Resolved')
        self.assertGreater(len(detail_data['data']['responses']), 0)

    def test_09_export_csv(self):
        """Test CSV file generation."""
        response = self.client.get('/api/export/csv')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, 'text/csv')
        self.assertIn('Content-Disposition', response.headers)
        
        # Verify CSV parsing
        csv_text = response.data.decode('utf-8')
        reader = csv.reader(io.StringIO(csv_text))
        header = next(reader)
        self.assertIn('Tracking Code', header)
        self.assertIn('Service Name', header)
        self.assertIn('Overall Rating', header)

    def test_10_export_json(self):
        """Test JSON data export."""
        response = self.client.get('/api/export/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, 'application/json')
        data = json.loads(response.data)
        self.assertIsInstance(data, list)

if __name__ == '__main__':
    unittest.main()
