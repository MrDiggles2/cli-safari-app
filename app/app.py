from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

# Database configuration
db_user = os.getenv('DB_USER', 'postgres')
db_password = os.getenv('DB_PASSWORD', 'postgres')
db_host = os.getenv('DB_HOST', 'localhost')
db_port = os.getenv('DB_PORT', '5432')
db_name = os.getenv('DB_NAME', 'counter_db')

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', None) or f'postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class UserCount(db.Model):
    __tablename__ = 'user_counts'
    
    user_id = db.Column(db.String(255), primary_key=True)
    count = db.Column(db.Integer, nullable=False, default=0)
    
    def to_dict(self):
        return {
            'user_id': self.user_id,
            'count': self.count
        }


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'}), 200


@app.route('/count', methods=['GET', 'POST'])
def count():
    """
    GET: Returns the current count for the user
    POST: Increments the count for the user and returns the new count
    """
    user_id = request.headers.get('X-User-Id')
    
    if not user_id:
        return jsonify({'error': 'X-User-Id header is required'}), 400
    
    if request.method == 'GET':
        # Get current count for user
        user_count = UserCount.query.get(user_id)
        if user_count is None:
            return jsonify({'user_id': user_id, 'count': 0}), 200
        return jsonify(user_count.to_dict()), 200
    
    elif request.method == 'POST':
        # Increment count for user
        user_count = UserCount.query.get(user_id)
        if user_count is None:
            user_count = UserCount(user_id=user_id, count=1)
            db.session.add(user_count)
        else:
            user_count.count += 1
        
        db.session.commit()
        return jsonify(user_count.to_dict()), 200


def init_db():
    """Initialize the database"""
    with app.app_context():
        db.create_all()


if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', 5000)), debug=True)
