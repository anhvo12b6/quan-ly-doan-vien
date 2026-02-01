"""
Chatbot Routes
Xử lý chat với AI về quy định Đoàn
"""
from flask import render_template, request, jsonify
from flask_login import login_required
from app.chatbot import bp
from app.chatbot.ai_service import ChatbotAI


@bp.route('/')
@login_required
def index():
    """Trang chatbot"""
    suggestions = ChatbotAI.get_suggestions()
    return render_template('chatbot/index.html',
                         title='Chatbot Tra cứu Quy định',
                         suggestions=suggestions)


@bp.route('/ask', methods=['POST'])
@login_required
def ask():
    """API: Hỏi chatbot"""
    data = request.get_json()
    question = data.get('question', '').strip()
    
    if not question:
        return jsonify({
            'success': False,
            'error': 'Câu hỏi không được để trống'
        }), 400
    
    # Gọi AI service
    result = ChatbotAI.get_answer(question)
    
    return jsonify({
        'success': True,
        'answer': result['answer'],
        'confidence': result['confidence'],
        'suggestions': result['suggestions']
    })


@bp.route('/suggestions')
@login_required
def get_suggestions():
    """API: Lấy câu hỏi gợi ý"""
    suggestions = ChatbotAI.get_suggestions()
    return jsonify({
        'success': True,
        'suggestions': suggestions
    })


@bp.route('/tts', methods=['POST'])
@login_required
def text_to_speech():
    """API: Chuyển text thành giọng nói tiếng Việt"""
    try:
        from gtts import gTTS
        import io
        from flask import send_file
        
        data = request.get_json()
        text = data.get('text', '').strip()
        
        if not text:
            return jsonify({
                'success': False,
                'error': 'Text không được để trống'
            }), 400
        
        # Tạo audio bằng gTTS
        tts = gTTS(text=text, lang='vi', slow=False)
        
        # Lưu vào memory buffer
        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)
        
        # Trả về audio file
        return send_file(
            audio_buffer,
            mimetype='audio/mpeg',
            as_attachment=False,
            download_name='speech.mp3'
        )
        
    except ImportError:
        return jsonify({
            'success': False,
            'error': 'Chưa cài gTTS. Chạy: pip install gtts'
        }), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
