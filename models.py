"""
Database models and data access layer for Campus Service Feedback System (PS-18)
"""
import sqlite3
import os
import uuid
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campus_feedback.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Campus Services Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS services (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        category TEXT NOT NULL,
        description TEXT NOT NULL,
        icon TEXT NOT NULL,
        location TEXT,
        contact_email TEXT,
        operating_hours TEXT,
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Anonymous Feedback Table (FR-004: Strict anonymization, no IP or user tracking)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS feedback (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tracking_code TEXT NOT NULL UNIQUE,
        service_id INTEGER NOT NULL,
        rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
        aspect_cleanliness INTEGER CHECK (aspect_cleanliness >= 1 AND aspect_cleanliness <= 5),
        aspect_speed INTEGER CHECK (aspect_speed >= 1 AND aspect_speed <= 5),
        aspect_staff INTEGER CHECK (aspect_staff >= 1 AND aspect_staff <= 5),
        aspect_accessibility INTEGER CHECK (aspect_accessibility >= 1 AND aspect_accessibility <= 5),
        comments TEXT,
        category_tag TEXT,
        sentiment TEXT DEFAULT 'neutral',
        status TEXT DEFAULT 'New' CHECK (status IN ('New', 'Under Review', 'In Progress', 'Resolved')),
        is_urgent INTEGER DEFAULT 0,
        admin_notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        resolved_at TIMESTAMP,
        FOREIGN KEY (service_id) REFERENCES services (id) ON DELETE CASCADE
    )
    ''')

    # Manager Responses Table (Feedback Loop / Response tracking)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS feedback_responses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        feedback_id INTEGER NOT NULL,
        responder_name TEXT NOT NULL,
        responder_role TEXT NOT NULL,
        message TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (feedback_id) REFERENCES feedback (id) ON DELETE CASCADE
    )
    ''')

    # Create Indexes for fast querying & analytics
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_feedback_service ON feedback(service_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_feedback_rating ON feedback(rating)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_feedback_created ON feedback(created_at)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_feedback_status ON feedback(status)')

    conn.commit()
    conn.close()

def get_services():
    """FR-001 & FR-006: Get all campus services with calculated average ratings and review counts."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = '''
    SELECT 
        s.id, s.name, s.category, s.description, s.icon, s.location, 
        s.contact_email, s.operating_hours, s.is_active,
        COALESCE(ROUND(AVG(f.rating), 2), 0.0) as average_rating,
        COUNT(f.id) as total_reviews,
        COALESCE(ROUND(AVG(f.aspect_cleanliness), 2), 0.0) as avg_cleanliness,
        COALESCE(ROUND(AVG(f.aspect_speed), 2), 0.0) as avg_speed,
        COALESCE(ROUND(AVG(f.aspect_staff), 2), 0.0) as avg_staff,
        COALESCE(ROUND(AVG(f.aspect_accessibility), 2), 0.0) as avg_accessibility
    FROM services s
    LEFT JOIN feedback f ON s.id = f.service_id
    WHERE s.is_active = 1
    GROUP BY s.id
    ORDER BY s.name ASC
    '''
    cursor.execute(query)
    rows = cursor.fetchall()
    services = [dict(row) for row in rows]
    conn.close()
    return services

def get_service_by_id(service_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = '''
    SELECT 
        s.*,
        COALESCE(ROUND(AVG(f.rating), 2), 0.0) as average_rating,
        COUNT(f.id) as total_reviews
    FROM services s
    LEFT JOIN feedback f ON s.id = f.service_id
    WHERE s.id = ?
    GROUP BY s.id
    '''
    cursor.execute(query, (service_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def create_feedback(data):
    """FR-002, FR-003, FR-004: Submit anonymous feedback securely with zero IP tracking."""
    conn = get_db_connection()
    cursor = conn.cursor()

    tracking_code = f"FB-{uuid.uuid4().hex[:8].upper()}"
    rating = int(data.get('rating', 5))
    comments = data.get('comments', '').strip() if data.get('comments') else None
    category_tag = data.get('category_tag', 'General')
    
    aspect_cleanliness = data.get('aspect_cleanliness')
    aspect_speed = data.get('aspect_speed')
    aspect_staff = data.get('aspect_staff')
    aspect_accessibility = data.get('aspect_accessibility')

    # Sentiment analysis rule based on rating & keywords
    sentiment = 'neutral'
    if rating >= 4:
        sentiment = 'positive'
    elif rating <= 2:
        sentiment = 'negative'

    is_urgent = 1 if rating <= 2 else 0

    cursor.execute('''
    INSERT INTO feedback (
        tracking_code, service_id, rating, aspect_cleanliness, aspect_speed,
        aspect_staff, aspect_accessibility, comments, category_tag,
        sentiment, is_urgent, status, created_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'New', CURRENT_TIMESTAMP)
    ''', (
        tracking_code, data['service_id'], rating, aspect_cleanliness,
        aspect_speed, aspect_staff, aspect_accessibility, comments,
        category_tag, sentiment, is_urgent
    ))
    
    feedback_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return {
        'id': feedback_id,
        'tracking_code': tracking_code,
        'service_id': data['service_id'],
        'rating': rating,
        'status': 'New',
        'is_urgent': bool(is_urgent)
    }

def get_feedback_list(filters=None):
    """FR-005: Retrieve filtered feedback entries for administrator dashboard."""
    conn = get_db_connection()
    cursor = conn.cursor()

    query = '''
    SELECT 
        f.id, f.tracking_code, f.service_id, s.name as service_name, s.icon as service_icon,
        f.rating, f.aspect_cleanliness, f.aspect_speed, f.aspect_staff, f.aspect_accessibility,
        f.comments, f.category_tag, f.sentiment, f.status, f.is_urgent, f.admin_notes,
        f.created_at, f.resolved_at,
        COUNT(fr.id) as response_count
    FROM feedback f
    JOIN services s ON f.service_id = s.id
    LEFT JOIN feedback_responses fr ON f.id = fr.feedback_id
    WHERE 1=1
    '''
    params = []

    if filters:
        if filters.get('service_id'):
            query += ' AND f.service_id = ?'
            params.append(int(filters['service_id']))
        if filters.get('rating'):
            query += ' AND f.rating = ?'
            params.append(int(filters['rating']))
        if filters.get('min_rating'):
            query += ' AND f.rating >= ?'
            params.append(int(filters['min_rating']))
        if filters.get('max_rating'):
            query += ' AND f.rating <= ?'
            params.append(int(filters['max_rating']))
        if filters.get('status'):
            query += ' AND f.status = ?'
            params.append(filters['status'])
        if filters.get('sentiment'):
            query += ' AND f.sentiment = ?'
            params.append(filters['sentiment'])
        if filters.get('is_urgent') is not None and str(filters.get('is_urgent')).strip() != '':
            query += ' AND f.is_urgent = ?'
            params.append(1 if str(filters['is_urgent']).lower() in ('1', 'true') else 0)
        if filters.get('start_date'):
            query += ' AND date(f.created_at) >= date(?)'
            params.append(filters['start_date'])
        if filters.get('end_date'):
            query += ' AND date(f.created_at) <= date(?)'
            params.append(filters['end_date'])
        if filters.get('search'):
            query += ' AND (f.comments LIKE ? OR f.tracking_code LIKE ? OR s.name LIKE ?)'
            search_pattern = f"%{filters['search']}%"
            params.extend([search_pattern, search_pattern, search_pattern])

    query += ' GROUP BY f.id ORDER BY f.created_at DESC'

    if filters and filters.get('limit'):
        query += ' LIMIT ?'
        params.append(int(filters['limit']))
        if filters.get('offset'):
            query += ' OFFSET ?'
            params.append(int(filters['offset']))

    cursor.execute(query, params)
    rows = cursor.fetchall()
    feedback_items = [dict(row) for row in rows]
    conn.close()
    return feedback_items

def get_feedback_by_tracking_code(tracking_code):
    """Retrieve feedback and public responses for student tracking."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
    SELECT 
        f.id, f.tracking_code, f.service_id, s.name as service_name, s.icon as service_icon,
        f.rating, f.aspect_cleanliness, f.aspect_speed, f.aspect_staff, f.aspect_accessibility,
        f.comments, f.category_tag, f.status, f.created_at, f.resolved_at
    FROM feedback f
    JOIN services s ON f.service_id = s.id
    WHERE f.tracking_code = ?
    ''', (tracking_code,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return None

    feedback_data = dict(row)

    cursor.execute('''
    SELECT responder_name, responder_role, message, created_at
    FROM feedback_responses
    WHERE feedback_id = ?
    ORDER BY created_at ASC
    ''', (feedback_data['id'],))
    responses = [dict(r) for r in cursor.fetchall()]
    feedback_data['responses'] = responses

    conn.close()
    return feedback_data

def get_feedback_detail(feedback_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
    SELECT 
        f.*, s.name as service_name, s.icon as service_icon
    FROM feedback f
    JOIN services s ON f.service_id = s.id
    WHERE f.id = ?
    ''', (feedback_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return None

    feedback_data = dict(row)

    cursor.execute('''
    SELECT id, responder_name, responder_role, message, created_at
    FROM feedback_responses
    WHERE feedback_id = ?
    ORDER BY created_at ASC
    ''', (feedback_id,))
    responses = [dict(r) for r in cursor.fetchall()]
    feedback_data['responses'] = responses

    conn.close()
    return feedback_data

def update_feedback_status(feedback_id, status, admin_notes=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    resolved_at = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S') if status == 'Resolved' else None
    
    if admin_notes is not None:
        cursor.execute('''
        UPDATE feedback
        SET status = ?, admin_notes = ?, resolved_at = COALESCE(?, resolved_at)
        WHERE id = ?
        ''', (status, admin_notes, resolved_at, feedback_id))
    else:
        cursor.execute('''
        UPDATE feedback
        SET status = ?, resolved_at = COALESCE(?, resolved_at)
        WHERE id = ?
        ''', (status, resolved_at, feedback_id))
        
    conn.commit()
    conn.close()
    return True

def add_feedback_response(feedback_id, responder_name, responder_role, message):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
    INSERT INTO feedback_responses (feedback_id, responder_name, responder_role, message)
    VALUES (?, ?, ?, ?)
    ''', (feedback_id, responder_name, responder_role, message))
    
    cursor.execute('''
    UPDATE feedback 
    SET status = CASE WHEN status = 'New' THEN 'In Progress' ELSE status END
    WHERE id = ?
    ''', (feedback_id,))

    conn.commit()
    conn.close()
    return True

def get_analytics_summary(days=30):
    """Aggregate KPI analytics for admin dashboard (FR-005, FR-006)."""
    conn = get_db_connection()
    cursor = conn.cursor()

    date_cutoff = (datetime.utcnow() - timedelta(days=days)).strftime('%Y-%m-%d %H:%M:%S')

    cursor.execute('''
    SELECT 
        COUNT(*) as total_feedback,
        COALESCE(ROUND(AVG(rating), 2), 0.0) as average_rating,
        SUM(CASE WHEN rating >= 4 THEN 1 ELSE 0 END) as positive_count,
        SUM(CASE WHEN rating = 3 THEN 1 ELSE 0 END) as neutral_count,
        SUM(CASE WHEN rating <= 2 THEN 1 ELSE 0 END) as negative_count,
        SUM(CASE WHEN is_urgent = 1 THEN 1 ELSE 0 END) as urgent_count,
        SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END) as resolved_count,
        SUM(CASE WHEN status = 'New' THEN 1 ELSE 0 END) as new_count
    FROM feedback
    WHERE created_at >= ?
    ''', (date_cutoff,))
    row = cursor.fetchone()
    overall_kpis = dict(row) if row else {}

    # Star rating distribution (1 to 5 stars)
    cursor.execute('''
    SELECT rating, COUNT(*) as count
    FROM feedback
    WHERE created_at >= ?
    GROUP BY rating
    ORDER BY rating ASC
    ''', (date_cutoff,))
    rating_counts = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    for r in cursor.fetchall():
        rating_counts[r['rating']] = r['count']

    # Rating breakdown by service
    cursor.execute('''
    SELECT 
        s.id, s.name, s.icon,
        COUNT(f.id) as review_count,
        COALESCE(ROUND(AVG(f.rating), 2), 0.0) as avg_rating,
        COALESCE(ROUND(AVG(f.aspect_cleanliness), 2), 0.0) as avg_cleanliness,
        COALESCE(ROUND(AVG(f.aspect_speed), 2), 0.0) as avg_speed,
        COALESCE(ROUND(AVG(f.aspect_staff), 2), 0.0) as avg_staff,
        COALESCE(ROUND(AVG(f.aspect_accessibility), 2), 0.0) as avg_accessibility
    FROM services s
    LEFT JOIN feedback f ON s.id = f.service_id AND f.created_at >= ?
    WHERE s.is_active = 1
    GROUP BY s.id
    ORDER BY avg_rating DESC
    ''', (date_cutoff,))
    services_performance = [dict(r) for r in cursor.fetchall()]

    # Aspect averages across all services
    cursor.execute('''
    SELECT 
        COALESCE(ROUND(AVG(aspect_cleanliness), 2), 0.0) as cleanliness,
        COALESCE(ROUND(AVG(aspect_speed), 2), 0.0) as speed,
        COALESCE(ROUND(AVG(aspect_staff), 2), 0.0) as staff,
        COALESCE(ROUND(AVG(aspect_accessibility), 2), 0.0) as accessibility
    FROM feedback
    WHERE created_at >= ?
    ''', (date_cutoff,))
    aspect_row = cursor.fetchone()
    aspect_averages = dict(aspect_row) if aspect_row else {}

    # Common category tags breakdown
    cursor.execute('''
    SELECT category_tag, COUNT(*) as count, ROUND(AVG(rating), 2) as avg_rating
    FROM feedback
    WHERE created_at >= ? AND category_tag IS NOT NULL
    GROUP BY category_tag
    ORDER BY count DESC
    LIMIT 8
    ''', (date_cutoff,))
    category_breakdown = [dict(r) for r in cursor.fetchall()]

    conn.close()

    total = overall_kpis.get('total_feedback', 0) or 0
    positive = overall_kpis.get('positive_count', 0) or 0
    resolved = overall_kpis.get('resolved_count', 0) or 0
    satisfaction_rate = round((positive / total * 100), 1) if total > 0 else 0.0
    resolution_rate = round((resolved / total * 100), 1) if total > 0 else 0.0

    return {
        'total_feedback': total,
        'average_rating': overall_kpis.get('average_rating', 0.0) or 0.0,
        'satisfaction_rate': satisfaction_rate,
        'resolution_rate': resolution_rate,
        'urgent_count': overall_kpis.get('urgent_count', 0) or 0,
        'new_count': overall_kpis.get('new_count', 0) or 0,
        'rating_distribution': rating_counts,
        'services_performance': services_performance,
        'aspect_averages': aspect_averages,
        'category_breakdown': category_breakdown
    }

def get_trend_data(days=14, service_id=None):
    """Calculate daily feedback volume and average rating trend."""
    conn = get_db_connection()
    cursor = conn.cursor()

    query = '''
    SELECT 
        date(created_at) as feedback_date,
        COUNT(*) as volume,
        ROUND(AVG(rating), 2) as daily_avg_rating
    FROM feedback
    WHERE date(created_at) >= date('now', ?)
    '''
    params = [f'-{days} days']

    if service_id:
        query += ' AND service_id = ?'
        params.append(int(service_id))

    query += ' GROUP BY date(created_at) ORDER BY feedback_date ASC'

    cursor.execute(query, params)
    rows = cursor.fetchall()
    trends = [dict(r) for r in rows]
    conn.close()
    return trends
