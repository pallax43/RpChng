from flask import render_template, request, jsonify, session, render_template_string
from app import app, db
from models import DivinationSession
from iching_service import IChingService
from openai_service import OpenAIService
from utils import format_interpretation
import uuid
import logging

iching = IChingService()
openai_service = OpenAIService()

@app.route('/')
def index():
    """Main landing page"""
    return render_template('index.html')

@app.route('/divination', methods=['GET', 'POST'])
def divination():
    """Handle divination requests"""
    if request.method == 'POST':
        try:
            question = request.form.get('question', '').strip()
            if not question:
                return jsonify({'error': 'Please provide a question for your divination.'}), 400
            
            # Generate session ID if not exists
            if 'session_id' not in session:
                session['session_id'] = str(uuid.uuid4())
            
            # Generate hexagram
            hexagram_result = iching.generate_hexagram()
            primary_hexagram = hexagram_result['primary']
            moving_lines = hexagram_result['moving_lines']
            related_hexagram = hexagram_result['related']
            
            # Get LLM interpretation with timeout protection
            logging.info(f"Starting interpretation for question: {question[:50]}...")
            interpretation = openai_service.get_interpretation(
                question, primary_hexagram, moving_lines, related_hexagram
            )
            logging.info("Interpretation completed successfully")
            
            # Save to database
            try:
                divination_session = DivinationSession()
                divination_session.question = question
                divination_session.hexagram_number = primary_hexagram['number']
                divination_session.moving_lines = ''.join(map(str, moving_lines))
                divination_session.related_hexagram_number = related_hexagram['number'] if related_hexagram else None
                divination_session.interpretation = interpretation
                divination_session.session_id = session['session_id']
                
                db.session.add(divination_session)
                db.session.commit()
                logging.info(f"Saved divination session: {divination_session.id}")
            except Exception as db_error:
                logging.warning(f"Failed to save to database: {db_error}")
                # Continue without database save - don't break the user experience
            
            return render_template('divination.html', 
                                 question=question,
                                 primary_hexagram=primary_hexagram,
                                 moving_lines=moving_lines,
                                 related_hexagram=related_hexagram,
                                 interpretation=format_interpretation(interpretation))
                                 
        except Exception as e:
            logging.error(f"Error in divination: {str(e)}")
            return render_template('divination.html', 
                                 error="An error occurred during divination. Please try again.")
    
    return render_template('divination.html')

@app.route('/about')
def about():
    """About the I Ching page"""
    return render_template('about.html')



@app.route('/api/history')
def get_history():
    """Get divination history for current session"""
    if 'session_id' not in session:
        return jsonify([])
    
    sessions = DivinationSession.query.filter_by(
        session_id=session['session_id']
    ).order_by(DivinationSession.timestamp.desc()).limit(10).all()
    
    history = []
    for s in sessions:
        history.append({
            'id': s.id,
            'question': s.question,
            'hexagram_number': s.hexagram_number,
            'hexagram_name': iching.get_hexagram_by_number(s.hexagram_number)['name_english'],
            'timestamp': s.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        })
    
    return jsonify(history)

@app.route('/api/hexagram/<int:number>')
def get_hexagram_info(number):
    """Get hexagram information by number"""
    try:
        hexagram = iching.get_hexagram_by_number(number)
        return jsonify(hexagram)
    except ValueError as e:
        return jsonify({'error': str(e)}), 404

@app.route('/debug')
def debug():
    """Debug page for testing functionality"""
    return render_template('debug.html')

@app.route('/mobile-debug')
def mobile_debug():
    """Mobile-friendly debug page for navigation testing"""
    return render_template('mobile_debug.html')

@app.route('/validate-hexagrams')
def validate_hexagrams():
    """Comprehensive hexagram validation endpoint"""
    from hexagram_validator import HexagramValidator
    
    validator = HexagramValidator()
    
    # Run comprehensive validation
    all_passed = validator.comprehensive_validation()
    
    # Generate a debug hexagram for display with correct trigram calculations
    result = validator.service.generate_hexagram()
    primary = result['primary']
    
    # Calculate the correct trigrams from the generated lines
    if isinstance(primary['lines'], str):
        line_values = [int(c) for c in primary['lines']]
    else:
        line_values = primary['lines']
        
    upper_lines = line_values[3:6]  # Lines 4-6
    lower_lines = line_values[0:3]  # Lines 1-3
    
    trigram_map = {
        '111': 'Heaven', '000': 'Earth', '100': 'Thunder', '010': 'Water',
        '001': 'Mountain', '011': 'Wind', '101': 'Fire', '110': 'Lake'
    }
    
    upper_binary = ''.join(str(x) for x in upper_lines)
    lower_binary = ''.join(str(x) for x in lower_lines)
    
    # Calculate correct trigrams
    calc_upper = trigram_map.get(upper_binary, 'Unknown')
    calc_lower = trigram_map.get(lower_binary, 'Unknown')
    
    # Override with correctly calculated trigrams
    primary['actual_upper_trigram'] = calc_upper
    primary['actual_lower_trigram'] = calc_lower
    
    # Find the correct hexagram number based on calculated trigrams
    correct_number = validator.service.find_hexagram_by_trigrams(calc_upper, calc_lower)
    correct_hexagram_data = None
    hexagram_mismatch = False
    
    if correct_number and correct_number != primary['number']:
        correct_hexagram_data = validator.service.get_hexagram_data(correct_number)
        hexagram_mismatch = True
    
    debug_result = {
        'primary': primary, 
        'related': result.get('related'),
        'calc_upper': calc_upper,
        'calc_lower': calc_lower,
        'stored_upper': primary.get('upper_trigram', 'Missing'),
        'stored_lower': primary.get('lower_trigram', 'Missing'),
        'correct_number': correct_number,
        'correct_hexagram_data': correct_hexagram_data,
        'hexagram_mismatch': hexagram_mismatch,
        'line_values': line_values,
        'upper_binary': upper_binary,
        'lower_binary': lower_binary
    }
    
    return render_template('validation_results.html', 
                         all_passed=all_passed, 
                         debug_result=debug_result)
