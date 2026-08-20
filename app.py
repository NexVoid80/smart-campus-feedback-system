"""
Campus Service Feedback System (PS-18)
Flask REST API and Application Server
"""
import io
import csv
import json
from datetime import datetime
from flask import Flask, render_template, request, jsonify, Response, send_from_directory
import models

app = Flask(__name__, static_folder='static', template_folder='templates')

@app.route('/')
def index():
    """Serve single-page web portal with Student and Admin views."""
    return render_template('index.html')

# ==========================================
# Campus Services Endpoints (FR-001, FR-006)
# ==========================================

@app.route('/api/services', methods=['GET'])
def get_services_api():
    """FR-001: Users can view available campus services with real-time average ratings."""
    try:
        services = models.get_services()
        return jsonify({
            'success': True,
            'count': len(services),
            'data': services
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/services/<int:service_id>', methods=['GET'])
def get_service_detail_api(service_id):
    """Retrieve single service profile with aggregate ratings."""
    try:
        service = models.get_service_by_id(service_id)
        if not service:
            return jsonify({'success': False, 'error': 'Campus service not found'}), 404
        return jsonify({'success': True, 'data': service}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==========================================
# Feedback Submission & Tracking (FR-002, FR-003, FR-004)
# ==========================================

@app.route('/api/feedback', methods=['POST'])
def submit_feedback_api():
    """
    FR-002: Submit rating (1-5 stars)
    FR-003: Add optional text feedback
    FR-004: Strict anonymity - no student identity or IP logging
    """
    try:
        data = request.get_json() or {}
        
        # Validation
        if not data.get('service_id'):
            return jsonify({'success': False, 'error': 'Please select a campus service.'}), 400
        
        rating = data.get('rating')
        if rating is None or not (1 <= int(rating) <= 5):
            return jsonify({'success': False, 'error': 'Rating must be an integer between 1 and 5.'}), 400

        # Validate aspects if provided
        for aspect in ['aspect_cleanliness', 'aspect_speed', 'aspect_staff', 'aspect_accessibility']:
            if data.get(aspect) is not None:
                val = int(data[aspect])
                if not (1 <= val <= 5):
                    data[aspect] = None

        result = models.create_feedback(data)

        return jsonify({
            'success': True,
            'message': 'Your feedback has been anonymously submitted. Thank you for helping improve campus services!',
            'data': result
        }), 201
    except ValueError as ve:
        return jsonify({'success': False, 'error': f'Invalid input format: {str(ve)}'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/feedback/track/<tracking_code>', methods=['GET'])
def track_feedback_api(tracking_code):
    """Allow students to check the status and manager responses anonymously using their reference code."""
    try:
        feedback = models.get_feedback_by_tracking_code(tracking_code.strip().upper())
        if not feedback:
            return jsonify({'success': False, 'error': 'No feedback found matching this tracking code.'}), 404
        return jsonify({'success': True, 'data': feedback}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==========================================
# Administrator Feedback & Analytics (FR-005)
# ==========================================

@app.route('/api/feedback', methods=['GET'])
def list_feedback_api():
    """FR-005: Query and filter feedback for admin dashboard."""
    try:
        filters = {
            'service_id': request.args.get('service_id'),
            'rating': request.args.get('rating'),
            'min_rating': request.args.get('min_rating'),
            'max_rating': request.args.get('max_rating'),
            'status': request.args.get('status'),
            'sentiment': request.args.get('sentiment'),
            'is_urgent': request.args.get('is_urgent'),
            'start_date': request.args.get('start_date'),
            'end_date': request.args.get('end_date'),
            'search': request.args.get('search'),
            'limit': request.args.get('limit', 100),
            'offset': request.args.get('offset', 0)
        }
        # Clean empty strings
        filters = {k: v for k, v in filters.items() if v is not None and v != ''}
        
        feedback_list = models.get_feedback_list(filters)
        return jsonify({
            'success': True,
            'count': len(feedback_list),
            'data': feedback_list
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/feedback/<int:feedback_id>', methods=['GET'])
def get_feedback_detail_api(feedback_id):
    """Get full feedback item with admin notes and manager responses."""
    try:
        item = models.get_feedback_detail(feedback_id)
        if not item:
            return jsonify({'success': False, 'error': 'Feedback entry not found'}), 404
        return jsonify({'success': True, 'data': item}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/feedback/<int:feedback_id>/status', methods=['PATCH'])
def update_status_api(feedback_id):
    """Update resolution status (New, Under Review, In Progress, Resolved)."""
    try:
        data = request.get_json() or {}
        new_status = data.get('status')
        admin_notes = data.get('admin_notes')

        if new_status not in ['New', 'Under Review', 'In Progress', 'Resolved']:
            return jsonify({'success': False, 'error': 'Invalid status. Must be New, Under Review, In Progress, or Resolved.'}), 400

        models.update_feedback_status(feedback_id, new_status, admin_notes)
        return jsonify({'success': True, 'message': f'Status updated to {new_status}'}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/feedback/<int:feedback_id>/respond', methods=['POST'])
def respond_feedback_api(feedback_id):
    """Add service manager response to feedback item."""
    try:
        data = request.get_json() or {}
        responder_name = data.get('responder_name', 'Campus Service Manager').strip()
        responder_role = data.get('responder_role', 'Administrator').strip()
        message = data.get('message', '').strip()

        if not message:
            return jsonify({'success': False, 'error': 'Response message cannot be empty.'}), 400

        models.add_feedback_response(feedback_id, responder_name, responder_role, message)
        
        # Check if status should also be changed
        if data.get('status'):
            models.update_feedback_status(feedback_id, data['status'])

        return jsonify({'success': True, 'message': 'Response recorded and linked to feedback successfully.'}), 201
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==========================================
# Real-time Analytics & Trends
# ==========================================

@app.route('/api/analytics/summary', methods=['GET'])
def get_analytics_summary_api():
    """FR-005 & FR-006: Aggregate ratings, KPI trends, distribution, and service breakdown."""
    try:
        days = int(request.args.get('days', 30))
        summary = models.get_analytics_summary(days=days)
        return jsonify({'success': True, 'data': summary}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/analytics/trends', methods=['GET'])
def get_trends_api():
    """Historical time-series ratings for interactive charting."""
    try:
        days = int(request.args.get('days', 14))
        service_id = request.args.get('service_id')
        trends = models.get_trend_data(days=days, service_id=service_id)
        return jsonify({'success': True, 'data': trends}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==========================================
# Export Capabilities (CSV & JSON)
# ==========================================

@app.route('/api/export/csv', methods=['GET'])
def export_csv_api():
    """Export filtered feedback dataset as CSV for reporting and compliance audits."""
    try:
        filters = {
            'service_id': request.args.get('service_id'),
            'rating': request.args.get('rating'),
            'status': request.args.get('status'),
            'sentiment': request.args.get('sentiment'),
            'is_urgent': request.args.get('is_urgent'),
            'start_date': request.args.get('start_date'),
            'end_date': request.args.get('end_date'),
            'search': request.args.get('search'),
            'limit': 1000
        }
        filters = {k: v for k, v in filters.items() if v is not None and v != ''}
        feedback_list = models.get_feedback_list(filters)

        output = io.StringIO()
        writer = csv.writer(output)
        
        # CSV Header
        writer.writerow([
            'Feedback ID', 'Tracking Code', 'Service Name', 'Overall Rating',
            'Cleanliness (1-5)', 'Speed (1-5)', 'Staff (1-5)', 'Accessibility (1-5)',
            'Category Tag', 'Sentiment', 'Urgent Flag', 'Status', 'Comments',
            'Submission Date', 'Resolution Date'
        ])

        for item in feedback_list:
            writer.writerow([
                item['id'],
                item['tracking_code'],
                item['service_name'],
                item['rating'],
                item.get('aspect_cleanliness') or 'N/A',
                item.get('aspect_speed') or 'N/A',
                item.get('aspect_staff') or 'N/A',
                item.get('aspect_accessibility') or 'N/A',
                item.get('category_tag') or 'General',
                item.get('sentiment') or 'neutral',
                'Yes' if item.get('is_urgent') else 'No',
                item.get('status') or 'New',
                item.get('comments') or '',
                item.get('created_at'),
                item.get('resolved_at') or 'Pending'
            ])

        output.seek(0)
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        filename = f"campus_feedback_export_{timestamp}.csv"

        return Response(
            output.getvalue(),
            mimetype="text/csv",
            headers={"Content-Disposition": f"attachment;filename={filename}"}
        )
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/export/json', methods=['GET'])
def export_json_api():
    """Export filtered feedback dataset as formatted JSON."""
    try:
        filters = {
            'service_id': request.args.get('service_id'),
            'rating': request.args.get('rating'),
            'status': request.args.get('status'),
            'limit': 1000
        }
        filters = {k: v for k, v in filters.items() if v is not None and v != ''}
        feedback_list = models.get_feedback_list(filters)
        
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        return Response(
            json.dumps(feedback_list, indent=2),
            mimetype="application/json",
            headers={"Content-Disposition": f"attachment;filename=campus_feedback_{timestamp}.json"}
        )
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    models.init_db()
    print("Starting Campus Service Feedback System on http://127.0.0.1:5000")
    app.run(host='127.0.0.1', port=5000, debug=True)
