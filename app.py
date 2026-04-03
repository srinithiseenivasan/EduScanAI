from flask import Flask, request, jsonify
from flask_cors import CORS
import google.generativeai as genai
import csv
import io

app = Flask(__name__)
CORS(app)

# ── Your Gemini API Key ──
genai.configure(api_key="AIzaSyAX2HdgHIWu3wCidjyuzxTB1WPUR9XC94o")
model = genai.GenerativeModel("gemini-1.5-flash")

# ── Analyze Exam Results ──
@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        data = request.get_json()
        csv_data = data['csv_data']
        student_name = data.get('student_name', 'Student')

        # Parse CSV
        reader = csv.DictReader(io.StringIO(csv_data))
        results = []
        weak_topics = []
        strong_topics = []

        for row in reader:
            score = float(row['Score'])
            total = float(row['Total'])
            percentage = (score / total) * 100

            results.append({
                'subject': row['Subject'],
                'topic': row['Topic'],
                'score': score,
                'total': total,
                'percentage': round(percentage, 1)
            })

            if percentage < 50:
                weak_topics.append(row['Topic'])
            else:
                strong_topics.append(row['Topic'])

        # ── Ask Gemini to Analyze ──
        prompt = f"""
        Student Name: {student_name}
        Exam Results: {results}
        Weak Topics (below 50%): {weak_topics}

        Based on these exam results:
        1. Identify the top 3 weakest concepts
        2. Give a 7-day personalized revision plan
        3. Suggest 2 YouTube search terms per weak topic
        4. Give a motivational message

        Reply in this exact JSON format:
        {{
            "weak_concepts": ["topic1", "topic2", "topic3"],
            "revision_plan": {{
                "Day 1": "Study X topic",
                "Day 2": "Study Y topic",
                "Day 3": "Practice Z",
                "Day 4": "Revise X and Y",
                "Day 5": "Mock test on weak topics",
                "Day 6": "Review mistakes",
                "Day 7": "Full revision"
            }},
            "resources": {{
                "topic1": ["YouTube search 1", "YouTube search 2"],
                "topic2": ["YouTube search 1", "YouTube search 2"]
            }},
            "motivation": "Your motivational message here"
        }}
        """

        response = model.generate_content(prompt)
        
        # Clean response
        text = response.text
        text = text.replace('```json', '').replace('```', '').strip()
        
        import json
        ai_result = json.loads(text)

        return jsonify({
            'success': True,
            'student_name': student_name,
            'results': results,
            'weak_topics': weak_topics,
            'strong_topics': strong_topics,
            'ai_analysis': ai_result
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

# ── Test Route ──
@app.route('/')
def home():
    return jsonify({'message': 'EduScan AI Backend Running! ✅'})

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)