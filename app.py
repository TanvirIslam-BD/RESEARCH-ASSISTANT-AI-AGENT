"""Flask Web Application for Research Assistant AI"""

import os
import uuid
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from research_agent import ResearchAssistantAgent
from multi_document_agent import MultiDocumentResearchAgent

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['SECRET_KEY'] = 'research-assistant-secret-key-2024'

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Store active agents by session_id
active_agents = {}


def get_or_create_agent(session_id: str) -> MultiDocumentResearchAgent:
    """Get existing agent or create new one for session"""
    if session_id not in active_agents:
        active_agents[session_id] = MultiDocumentResearchAgent(session_id=session_id)
    return active_agents[session_id]


@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')


@app.route('/api/upload', methods=['POST'])
def upload_pdf():
    """
    Upload PDF endpoint

    Form data:
        file: PDF file
        session_id: Session identifier

    Returns:
        JSON with success status and document info
    """
    try:
        # Validate request
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No file provided'
            }), 400

        file = request.files['file']
        session_id = request.form.get('session_id')

        if not session_id:
            return jsonify({
                'success': False,
                'error': 'No session_id provided'
            }), 400

        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400

        if not file.filename.lower().endswith('.pdf'):
            return jsonify({
                'success': False,
                'error': 'Only PDF files are supported'
            }), 400

        # Save file
        filename = secure_filename(file.filename)
        file_id = str(uuid.uuid4())
        safe_filename = f"{file_id}_{filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_filename)
        file.save(file_path)

        # Process PDF with agent
        agent = get_or_create_agent(session_id)
        document_name = os.path.splitext(filename)[0]

        result = agent.upload_pdf(
            pdf_path=file_path,
            document_name=document_name
        )

        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'document': {
                    'document_id': result['document_id'],
                    'name': document_name,
                    'chunks_count': result['chunks_count'],
                    'file_path': file_path
                }
            })
        else:
            return jsonify({
                'success': False,
                'error': result.get('error', 'Upload failed')
            }), 500

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/query', methods=['POST'])
def query():
    """
    Query endpoint

    JSON body:
        session_id: Session identifier
        question: User question
        document_id: Optional specific document to query

    Returns:
        JSON with answer and sources
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        question = data.get('question')
        document_id = data.get('document_id')

        if not session_id or not question:
            return jsonify({
                'success': False,
                'error': 'Missing session_id or question'
            }), 400

        # Get agent
        agent = get_or_create_agent(session_id)

        # Query agent
        answer = agent.query(question, document_id=document_id)

        # Get sources from last retrieval
        sources = []
        try:
            context_items = agent.memory_manager.retrieve_relevant_context(
                query=question,
                n_results=3,
                filter_by_document=document_id
            )

            for item in context_items:
                sources.append({
                    'document_name': item['metadata'].get('document_name', 'Unknown'),
                    'chunk_index': item['metadata'].get('chunk_index', 0),
                    'text_preview': item['text'][:150] + '...'
                })
        except:
            pass

        return jsonify({
            'success': True,
            'answer': answer,
            'sources': sources
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/summary', methods=['POST'])
def generate_summary():
    """
    Generate document summary endpoint

    JSON body:
        session_id: Session identifier
        document_id: Document to summarize

    Returns:
        JSON with summary
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        document_id = data.get('document_id')

        if not session_id or not document_id:
            return jsonify({
                'success': False,
                'error': 'Missing session_id or document_id'
            }), 400

        # Get agent
        agent = get_or_create_agent(session_id)

        # Generate summary
        summary = agent.generate_summary(document_id)

        return jsonify({
            'success': True,
            'summary': summary
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/cross-reference', methods=['POST'])
def cross_reference():
    """
    Cross-reference query across multiple documents

    JSON body:
        session_id: Session identifier
        question: Question to ask
        document_ids: List of document IDs (optional)

    Returns:
        JSON with cross-referenced answer and sources
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        question = data.get('question')
        document_ids = data.get('document_ids')

        if not session_id or not question:
            return jsonify({
                'success': False,
                'error': 'Missing session_id or question'
            }), 400

        # Get agent
        agent = get_or_create_agent(session_id)

        # Cross-reference query
        result = agent.cross_reference_query(question, document_ids)

        return jsonify({
            'success': True,
            'answer': result['answer'],
            'sources': result['sources'],
            'documents_referenced': result['documents_referenced']
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/compare', methods=['POST'])
def compare_documents():
    """
    Compare multiple documents

    JSON body:
        session_id: Session identifier
        document_ids: List of document IDs to compare
        aspect: Optional specific aspect to compare

    Returns:
        JSON with comparison analysis
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        document_ids = data.get('document_ids', [])
        aspect = data.get('aspect')

        if not session_id or len(document_ids) < 2:
            return jsonify({
                'success': False,
                'error': 'Missing session_id or need at least 2 documents'
            }), 400

        # Get agent
        agent = get_or_create_agent(session_id)

        # Compare documents
        comparison = agent.compare_documents(document_ids, aspect)

        return jsonify({
            'success': True,
            'comparison': comparison
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stats', methods=['POST'])
def get_stats():
    """
    Get memory statistics

    JSON body:
        session_id: Session identifier

    Returns:
        JSON with memory stats
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id')

        if not session_id:
            return jsonify({
                'success': False,
                'error': 'Missing session_id'
            }), 400

        # Get agent
        agent = get_or_create_agent(session_id)

        # Get stats
        stats = agent.get_memory_stats()

        return jsonify({
            'success': True,
            'data': stats
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/documents', methods=['POST'])
def list_documents():
    """
    List all documents for session

    JSON body:
        session_id: Session identifier

    Returns:
        JSON with document list
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id')

        if not session_id:
            return jsonify({
                'success': False,
                'error': 'Missing session_id'
            }), 400

        # Get agent
        agent = get_or_create_agent(session_id)

        # Get documents
        documents = agent.list_documents()

        return jsonify({
            'success': True,
            'documents': documents
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/clear-session', methods=['POST'])
def clear_session():
    """
    Clear short-term memory for session

    JSON body:
        session_id: Session identifier

    Returns:
        JSON with success status
    """
    try:
        data = request.get_json()
        session_id = data.get('session_id')

        if not session_id:
            return jsonify({
                'success': False,
                'error': 'Missing session_id'
            }), 400

        # Get agent
        if session_id in active_agents:
            agent = active_agents[session_id]
            agent.clear_session()

        return jsonify({
            'success': True,
            'message': 'Session cleared'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error"""
    return jsonify({
        'success': False,
        'error': 'File too large. Maximum size is 50MB.'
    }), 413


@app.errorhandler(500)
def internal_error(error):
    """Handle internal server errors"""
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500


if __name__ == '__main__':
    print("=" * 60)
    print("Research Assistant AI Web Application")
    print("=" * 60)
    print("\nAccess the app at: http://localhost:5000")
    print("\nFeatures:")
    print("   - PDF Upload & Processing")
    print("   - Intelligent Q&A with Memory")
    print("   - Multi-document Cross-referencing")
    print("   - Document Summarization")
    print("   - Real-time Chat Interface")
    print("\nReady to assist with your research!\n")
    print("=" * 60)

    app.run(debug=True, host='0.0.0.0', port=5000)
